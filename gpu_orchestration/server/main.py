"""
FastAPI GPU Orchestration Server
Main REST API for job management and result retrieval
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks, Query
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import logging
from datetime import datetime
from typing import Optional, List
import json
import os

from .models import (
    JobType, JobStatus, JobPriority, JobSubmission, JobResponse, 
    JobStatus_Model, JobResult, WorkerRegister, WorkerHeartbeat,
    EmbeddingRequest, ClusteringRequest, ClassificationRequest, FoundationPipelineRequest
)
from .queue import JobQueue, Job

# ==================== SETUP ====================
app = FastAPI(
    title="GPU Orchestration Server",
    description="Distribute GPU tasks to workers (Colab, RunPod, etc)",
    version="1.0.0"
)

# CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize queue
queue = JobQueue(storage_dir=os.getenv("QUEUE_STORAGE_DIR", "./gpu_orchestration/storage"))

# Worker registry
workers = {}


# ==================== HEALTH & INFO ====================

@app.get("/health")
async def health_check():
    """Server health check"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


@app.get("/stats")
async def get_stats():
    """Get queue statistics"""
    stats = queue.get_stats()
    stats['workers_online'] = len(workers)
    stats['timestamp'] = datetime.now().isoformat()
    return stats


# ==================== JOB SUBMISSION ====================

@app.post("/api/v1/jobs/submit", response_model=JobResponse)
async def submit_job(job: JobSubmission):
    """Submit a new GPU task"""
    try:
        job_id = queue.submit_job(
            job_type=job.job_type,
            payload=job.payload,
            priority=job.priority,
            timeout_seconds=job.timeout_seconds,
            callback_url=job.callback_url
        )
        
        # Update to QUEUED status
        queue.update_job_status(
            job_id, 
            JobStatus.QUEUED,
            message="Job queued and waiting for worker"
        )
        
        logger.info(f"Job submitted: {job_id} (type: {job.job_type}, priority: {job.priority})")
        
        return JobResponse(
            job_id=job_id,
            status=JobStatus.QUEUED,
            created_at=datetime.now(),
            estimated_wait_minutes=5
        )
    
    except Exception as e:
        logger.error(f"Failed to submit job: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/jobs/embedding")
async def submit_embedding_job(req: EmbeddingRequest):
    """Convenience endpoint for embedding jobs"""
    job_payload = {
        'texts': req.texts,
        'model': req.model,
        'batch_size': req.batch_size
    }
    
    job_id = queue.submit_job(
        job_type=JobType.EMBEDDING,
        payload=job_payload,
        priority=JobPriority.MEDIUM
    )
    
    queue.update_job_status(job_id, JobStatus.QUEUED)
    
    return JobResponse(
        job_id=job_id,
        status=JobStatus.QUEUED,
        created_at=datetime.now(),
        estimated_wait_minutes=5
    )


@app.post("/api/v1/jobs/clustering")
async def submit_clustering_job(req: ClusteringRequest):
    """Convenience endpoint for clustering jobs"""
    job_payload = {
        'features': req.features,
        'method': req.method,
        'min_cluster_size': req.min_cluster_size,
        'n_clusters': req.n_clusters
    }
    
    job_id = queue.submit_job(
        job_type=JobType.CLUSTERING,
        payload=job_payload,
        priority=JobPriority.MEDIUM
    )
    
    queue.update_job_status(job_id, JobStatus.QUEUED)
    
    return JobResponse(
        job_id=job_id,
        status=JobStatus.QUEUED,
        created_at=datetime.now(),
        estimated_wait_minutes=5
    )


@app.post("/api/v1/jobs/foundation-pipeline")
async def submit_pipeline_job(req: FoundationPipelineRequest):
    """Submit foundation pipeline job"""
    job_payload = {
        'json_data': req.json_data,
        'domain': req.domain,
        'user_metadata': req.user_metadata or {}
    }
    
    job_id = queue.submit_job(
        job_type=JobType.FOUNDATION_PIPELINE,
        payload=job_payload,
        priority=JobPriority.HIGH,
        timeout_seconds=7200
    )
    
    queue.update_job_status(job_id, JobStatus.QUEUED)
    
    return JobResponse(
        job_id=job_id,
        status=JobStatus.QUEUED,
        created_at=datetime.now(),
        estimated_wait_minutes=10
    )


# ==================== JOB STATUS & RESULTS ====================

@app.get("/api/v1/jobs/{job_id}/status", response_model=JobStatus_Model)
async def get_job_status(job_id: str):
    """Get job status"""
    job = queue.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
    
    return JobStatus_Model(
        job_id=job.job_id,
        status=job.status,
        job_type=job.job_type,
        priority=job.priority,
        created_at=job.created_at,
        started_at=job.started_at,
        completed_at=job.completed_at,
        progress_percent=job.progress_percent,
        status_message=job.status_message,
        worker_id=job.worker_id
    )


@app.get("/api/v1/jobs/{job_id}/result", response_model=JobResult)
async def get_job_result(job_id: str):
    """Get job result (only if completed)"""
    job = queue.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
    
    if job.status == JobStatus.PENDING or job.status == JobStatus.QUEUED:
        raise HTTPException(
            status_code=202, 
            detail=f"Job still queued. Current jobs ahead: {len(queue.get_queue())}"
        )
    
    if job.status == JobStatus.PROCESSING:
        raise HTTPException(
            status_code=202,
            detail=f"Job processing. Progress: {job.progress_percent}%"
        )
    
    result_data = queue.get_result(job_id)
    if not result_data:
        raise HTTPException(status_code=500, detail="Result not found")
    
    return JobResult(
        job_id=result_data['job_id'],
        status=JobStatus(result_data['status']),
        result=result_data.get('result'),
        error=result_data.get('error'),
        execution_time_seconds=result_data.get('execution_time_seconds', 0),
        result_size_mb=result_data.get('result_size_mb', 0),
        created_at=datetime.fromisoformat(result_data['created_at']),
        completed_at=datetime.fromisoformat(result_data['completed_at']) if result_data.get('completed_at') else None
    )


@app.get("/api/v1/jobs", response_model=List[JobStatus_Model])
async def list_jobs(status: Optional[str] = None, limit: int = Query(50, le=100)):
    """List jobs"""
    status_filter = JobStatus(status) if status else None
    jobs = queue.list_jobs(status=status_filter, limit=limit)
    
    return [
        JobStatus_Model(
            job_id=job.job_id,
            status=job.status,
            job_type=job.job_type,
            priority=job.priority,
            created_at=job.created_at,
            started_at=job.started_at,
            completed_at=job.completed_at,
            progress_percent=job.progress_percent,
            status_message=job.status_message,
            worker_id=job.worker_id
        )
        for job in jobs
    ]


# ==================== WORKER MANAGEMENT ====================

@app.post("/api/v1/workers/register")
async def register_worker(worker: WorkerRegister):
    """Register a GPU worker"""
    workers[worker.worker_id] = {
        'gpu_type': worker.gpu_type,
        'max_concurrent_jobs': worker.max_concurrent_jobs,
        'supported_job_types': [jt.value for jt in worker.supported_job_types],
        'location': worker.location,
        'registered_at': datetime.now().isoformat(),
        'last_heartbeat': datetime.now().isoformat()
    }
    
    logger.info(f"Worker registered: {worker.worker_id} ({worker.gpu_type})")
    
    return {"status": "registered", "worker_id": worker.worker_id}


@app.get("/api/v1/workers/dequeue/{worker_id}")
async def dequeue_job(worker_id: str, job_type: Optional[str] = None):
    """Worker polls for next job"""
    if worker_id not in workers:
        raise HTTPException(status_code=401, detail="Worker not registered")
    
    jt = JobType(job_type) if job_type else None
    pending = queue.get_queue(job_type=jt, limit=1)
    
    if not pending:
        return {"job_id": None, "message": "No jobs available"}
    
    job = pending[0]
    queue.update_job_status(
        job.job_id,
        JobStatus.PROCESSING,
        message=f"Assigned to worker {worker_id}",
        progress=5,
        worker_id=worker_id
    )
    
    logger.info(f"Job {job.job_id} assigned to worker {worker_id}")
    
    return {
        'job_id': job.job_id,
        'job_type': job.job_type.value,
        'payload': job.payload,
        'timeout_seconds': job.timeout_seconds
    }


@app.post("/api/v1/workers/{worker_id}/heartbeat")
async def worker_heartbeat(worker_id: str, heartbeat: WorkerHeartbeat):
    """Worker sends heartbeat"""
    if worker_id not in workers:
        raise HTTPException(status_code=401, detail="Worker not registered")
    
    workers[worker_id]['last_heartbeat'] = datetime.now().isoformat()
    workers[worker_id]['status'] = heartbeat.status
    workers[worker_id]['jobs_completed'] = heartbeat.jobs_completed
    
    return {"status": "acknowledged"}


@app.post("/api/v1/jobs/{job_id}/progress")
async def update_progress(job_id: str, progress: int = Query(..., ge=0, le=100), 
                         message: str = "Processing"):
    """Worker reports job progress"""
    job = queue.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    queue.update_job_status(job_id, JobStatus.PROCESSING, message=message, progress=progress)
    logger.debug(f"Job {job_id} progress: {progress}%")
    
    return {"status": "updated"}


@app.post("/api/v1/jobs/{job_id}/complete")
async def complete_job(job_id: str, result: dict, execution_time_seconds: float):
    """Worker reports job completion"""
    job = queue.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    queue.set_result(job_id, result, execution_time_seconds)
    logger.info(f"Job {job_id} completed in {execution_time_seconds:.2f}s")
    
    return {"status": "completed", "job_id": job_id}


@app.post("/api/v1/jobs/{job_id}/fail")
async def fail_job(job_id: str, error: str, execution_time_seconds: float = 0):
    """Worker reports job failure"""
    job = queue.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    queue.set_error(job_id, error, execution_time_seconds)
    logger.error(f"Job {job_id} failed: {error}")
    
    return {"status": "failed", "job_id": job_id}


@app.get("/api/v1/workers")
async def list_workers():
    """List all registered workers"""
    return {
        'total_workers': len(workers),
        'workers': workers
    }


# ==================== CONVENIENCE ====================

@app.get("/dashboard")
async def dashboard():
    """Simple dashboard HTML"""
    stats = queue.get_stats()
    jobs = queue.list_jobs(limit=20)
    
    html = f"""
    <html>
    <head><title>GPU Orchestration Dashboard</title>
    <style>
        body {{ font-family: monospace; margin: 20px; background: #1a1a1a; color: #fff; }}
        .stat {{ background: #333; padding: 10px; margin: 5px; }}
        .job {{ background: #2a2a2a; padding: 8px; margin: 5px; border-left: 3px solid #00ff00; }}
        .pending {{ border-left-color: #ffaa00; }}
        .processing {{ border-left-color: #00aaff; }}
        .completed {{ border-left-color: #00ff00; }}
        .failed {{ border-left-color: #ff0000; }}
    </style>
    </head>
    <body>
        <h1>🚀 GPU Orchestration Dashboard</h1>
        <h2>Queue Stats</h2>
        <div class="stat">Total Jobs: {stats['total_jobs']}</div>
        <div class="stat">Pending: {stats['pending']} | Queued: {stats['queued']} | Processing: {stats['processing']}</div>
        <div class="stat">Completed: {stats['completed']} | Failed: {stats['failed']}</div>
        <div class="stat">Workers Online: {len(workers)}</div>
        
        <h2>Recent Jobs</h2>
        {''.join([
            f'<div class="job {job.status.value}"><b>{job.job_id}</b> ({job.job_type.value}) - {job.status.value}</div>'
            for job in jobs
        ])}
    </body>
    </html>
    """
    return JSONResponse(content={"html": html})


# ==================== MAIN ====================

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "0.0.0.0")
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=os.getenv("RELOAD", "false").lower() == "true",
        workers=1
    )
