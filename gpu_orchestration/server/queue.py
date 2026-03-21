"""
Queue and Storage Management for GPU Jobs
Manages job persistence, queue operations, and result storage
"""

import json
import os
import time
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, asdict
import threading
from .models import JobStatus, JobType, JobPriority


@dataclass
class Job:
    """Internal job representation"""
    job_id: str
    job_type: JobType
    status: JobStatus
    priority: JobPriority
    payload: Dict[str, Any]
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    worker_id: Optional[str] = None
    progress_percent: int = 0
    status_message: str = "Queued"
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    timeout_seconds: int = 3600
    callback_url: Optional[str] = None


class JobQueue:
    """File-based job queue and result storage"""
    
    def __init__(self, storage_dir: str = "./gpu_orchestration/storage"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        
        self.jobs_dir = self.storage_dir / "jobs"
        self.results_dir = self.storage_dir / "results"
        self.queue_dir = self.storage_dir / "queue"
        
        for d in [self.jobs_dir, self.results_dir, self.queue_dir]:
            d.mkdir(exist_ok=True)
        
        self._lock = threading.RLock()
    
    def _serialize_job(self, job: Job) -> Dict[str, Any]:
        """Convert Job dataclass to JSON-serializable dict"""
        data = asdict(job)
        data['created_at'] = job.created_at.isoformat()
        data['started_at'] = job.started_at.isoformat() if job.started_at else None
        data['completed_at'] = job.completed_at.isoformat() if job.completed_at else None
        data['status'] = job.status.value
        data['job_type'] = job.job_type.value
        data['priority'] = job.priority.value
        return data
    
    def _deserialize_job(self, data: Dict[str, Any]) -> Job:
        """Reconstruct Job from JSON data"""
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        data['started_at'] = datetime.fromisoformat(data['started_at']) if data['started_at'] else None
        data['completed_at'] = datetime.fromisoformat(data['completed_at']) if data['completed_at'] else None
        data['status'] = JobStatus(data['status'])
        data['job_type'] = JobType(data['job_type'])
        data['priority'] = JobPriority(data['priority'])
        return Job(**data)
    
    def submit_job(self, 
                   job_type: JobType, 
                   payload: Dict[str, Any],
                   priority: JobPriority = JobPriority.MEDIUM,
                   timeout_seconds: int = 3600,
                   callback_url: Optional[str] = None) -> str:
        """Submit a new job to the queue"""
        with self._lock:
            job_id = str(uuid.uuid4())[:12]
            
            job = Job(
                job_id=job_id,
                job_type=job_type,
                status=JobStatus.PENDING,
                priority=priority,
                payload=payload,
                created_at=datetime.now(),
                timeout_seconds=timeout_seconds,
                callback_url=callback_url
            )
            
            # Save job metadata
            job_file = self.jobs_dir / f"{job_id}.json"
            with open(job_file, 'w') as f:
                json.dump(self._serialize_job(job), f, indent=2)
            
            # Add to queue
            queue_file = self.queue_dir / f"{job_id}.queue"
            queue_file.touch()
            
            return job_id
    
    def get_job(self, job_id: str) -> Optional[Job]:
        """Retrieve job by ID"""
        with self._lock:
            job_file = self.jobs_dir / f"{job_id}.json"
            if not job_file.exists():
                return None
            
            with open(job_file, 'r') as f:
                data = json.load(f)
            return self._deserialize_job(data)
    
    def update_job_status(self, job_id: str, status: JobStatus, 
                         message: str = "", progress: int = 0,
                         worker_id: Optional[str] = None):
        """Update job status"""
        with self._lock:
            job = self.get_job(job_id)
            if not job:
                return
            
            job.status = status
            job.status_message = message
            job.progress_percent = progress
            if worker_id:
                job.worker_id = worker_id
            
            if status == JobStatus.PROCESSING and not job.started_at:
                job.started_at = datetime.now()
            elif status == JobStatus.COMPLETED:
                job.completed_at = datetime.now()
            elif status == JobStatus.FAILED:
                job.completed_at = datetime.now()
            
            job_file = self.jobs_dir / f"{job_id}.json"
            with open(job_file, 'w') as f:
                json.dump(self._serialize_job(job), f, indent=2)
    
    def set_result(self, job_id: str, result: Dict[str, Any], 
                   execution_time_seconds: float):
        """Store job result"""
        with self._lock:
            job = self.get_job(job_id)
            if not job:
                return
            
            result_data = {
                'job_id': job_id,
                'status': JobStatus.COMPLETED.value,
                'result': result,
                'error': None,
                'execution_time_seconds': execution_time_seconds,
                'result_size_mb': len(json.dumps(result)) / 1024 / 1024,
                'created_at': job.created_at.isoformat(),
                'completed_at': datetime.now().isoformat()
            }
            
            result_file = self.results_dir / f"{job_id}.json"
            with open(result_file, 'w') as f:
                json.dump(result_data, f, indent=2)
            
            job.result = result
            job.status = JobStatus.COMPLETED
            job.completed_at = datetime.now()
            
            job_file = self.jobs_dir / f"{job_id}.json"
            with open(job_file, 'w') as f:
                json.dump(self._serialize_job(job), f, indent=2)
    
    def set_error(self, job_id: str, error: str, execution_time_seconds: float = 0):
        """Mark job as failed with error message"""
        with self._lock:
            job = self.get_job(job_id)
            if not job:
                return
            
            result_data = {
                'job_id': job_id,
                'status': JobStatus.FAILED.value,
                'result': None,
                'error': error,
                'execution_time_seconds': execution_time_seconds,
                'result_size_mb': 0,
                'created_at': job.created_at.isoformat(),
                'completed_at': datetime.now().isoformat()
            }
            
            result_file = self.results_dir / f"{job_id}.json"
            with open(result_file, 'w') as f:
                json.dump(result_data, f, indent=2)
            
            job.error = error
            job.status = JobStatus.FAILED
            job.completed_at = datetime.now()
            
            job_file = self.jobs_dir / f"{job_id}.json"
            with open(job_file, 'w') as f:
                json.dump(self._serialize_job(job), f, indent=2)
    
    def get_result(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve job result"""
        with self._lock:
            result_file = self.results_dir / f"{job_id}.json"
            if not result_file.exists():
                return None
            
            with open(result_file, 'r') as f:
                return json.load(f)
    
    def get_queue(self, job_type: Optional[JobType] = None, 
                  limit: int = 10) -> List[Job]:
        """Get next jobs from queue sorted by priority"""
        with self._lock:
            pending_jobs = []
            
            for job_file in self.jobs_dir.glob("*.json"):
                with open(job_file, 'r') as f:
                    job_data = json.load(f)
                
                if job_data['status'] in [JobStatus.PENDING.value, JobStatus.QUEUED.value]:
                    if job_type is None or job_data['job_type'] == job_type.value:
                        pending_jobs.append(self._deserialize_job(job_data))
            
            # Sort by priority (descending) and then by creation time
            priority_order = {JobPriority.CRITICAL.value: 4, JobPriority.HIGH.value: 3, 
                            JobPriority.MEDIUM.value: 2, JobPriority.LOW.value: 1}
            
            pending_jobs.sort(
                key=lambda j: (priority_order.get(j.priority.value, 0), -j.created_at.timestamp()),
                reverse=True
            )
            
            return pending_jobs[:limit]
    
    def list_jobs(self, status: Optional[JobStatus] = None, limit: int = 100) -> List[Job]:
        """List all jobs, optionally filtered by status"""
        with self._lock:
            jobs = []
            
            for job_file in self.jobs_dir.glob("*.json"):
                with open(job_file, 'r') as f:
                    job_data = json.load(f)
                
                if status is None or job_data['status'] == status.value:
                    jobs.append(self._deserialize_job(job_data))
            
            # Sort by creation time descending
            jobs.sort(key=lambda j: j.created_at.timestamp(), reverse=True)
            return jobs[:limit]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get queue statistics"""
        with self._lock:
            all_jobs = []
            for job_file in self.jobs_dir.glob("*.json"):
                with open(job_file, 'r') as f:
                    all_jobs.append(json.load(f))
            
            stats = {
                'total_jobs': len(all_jobs),
                'pending': sum(1 for j in all_jobs if j['status'] == JobStatus.PENDING.value),
                'queued': sum(1 for j in all_jobs if j['status'] == JobStatus.QUEUED.value),
                'processing': sum(1 for j in all_jobs if j['status'] == JobStatus.PROCESSING.value),
                'completed': sum(1 for j in all_jobs if j['status'] == JobStatus.COMPLETED.value),
                'failed': sum(1 for j in all_jobs if j['status'] == JobStatus.FAILED.value),
            }
            
            return stats
