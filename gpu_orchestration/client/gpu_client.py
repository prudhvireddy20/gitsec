"""
Python Client for GPU Orchestration Server
Use from VS Code or local scripts to submit jobs and check results
"""

import requests
import time
import json
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class JobInfo:
    """Job information"""
    job_id: str
    status: str
    job_type: str
    priority: str
    created_at: str
    progress_percent: int = 0
    message: str = ""


class GPUClient:
    """Client for submitting and monitoring GPU jobs"""
    
    def __init__(self, server_url: str = "http://localhost:8000"):
        self.server_url = server_url.rstrip("/")
        self.session = requests.Session()
        self._verify_connection()
    
    def _verify_connection(self):
        """Verify server is reachable"""
        try:
            resp = self.session.get(f"{self.server_url}/health", timeout=5)
            resp.raise_for_status()
            logger.info(f"✓ Connected to GPU server at {self.server_url}")
        except Exception as e:
            logger.warning(f"⚠️  Cannot connect to GPU server: {e}")
            logger.info("   Server may not be running. Start with: python -m gpu_orchestration.server")
    
    # ==================== EMBEDDING JOBS ====================
    
    def embed_texts(self, texts: List[str], model: str = "all-MiniLM-L6-v2",
                   wait: bool = False) -> str:
        """Submit text embedding job"""
        payload = {
            "job_type": "embedding",
            "priority": "medium",
            "payload": {
                "texts": texts,
                "model": model,
                "batch_size": 32
            }
        }
        
        resp = self.session.post(f"{self.server_url}/api/v1/jobs/submit", json=payload)
        resp.raise_for_status()
        data = resp.json()
        job_id = data['job_id']
        
        logger.info(f"📤 Embedding job submitted: {job_id}")
        
        if wait:
            return self.wait_for_result(job_id)
        return job_id
    
    # ==================== CLUSTERING JOBS ====================
    
    def cluster_features(self, features: List[List[float]], method: str = "hdbscan",
                        wait: bool = False) -> str:
        """Submit clustering job"""
        payload = {
            "job_type": "clustering",
            "priority": "medium",
            "payload": {
                "features": features,
                "method": method,
                "min_cluster_size": 2
            }
        }
        
        resp = self.session.post(f"{self.server_url}/api/v1/jobs/submit", json=payload)
        resp.raise_for_status()
        data = resp.json()
        job_id = data['job_id']
        
        logger.info(f"📤 Clustering job submitted: {job_id}")
        
        if wait:
            return self.wait_for_result(job_id)
        return job_id
    
    # ==================== FOUNDATION PIPELINE ====================
    
    def run_foundation_pipeline(self, json_data: Dict[str, Any], domain: str,
                               wait: bool = False, timeout: int = 0) -> str:
        """Submit foundation pipeline job"""
        payload = {
            "job_type": "foundation_pipeline",
            "priority": "high",
            "payload": {
                "json_data": json_data,
                "domain": domain
            },
            "timeout_seconds": timeout or 7200
        }
        
        resp = self.session.post(f"{self.server_url}/api/v1/jobs/submit", json=payload)
        resp.raise_for_status()
        data = resp.json()
        job_id = data['job_id']
        
        logger.info(f"📤 Foundation pipeline submitted: {job_id} (domain: {domain})")
        
        if wait:
            return self.wait_for_result(job_id, timeout=timeout or 3600)
        return job_id
    
    # ==================== JOB MANAGEMENT ====================
    
    def get_status(self, job_id: str) -> JobInfo:
        """Get job status"""
        resp = self.session.get(f"{self.server_url}/api/v1/jobs/{job_id}/status")
        resp.raise_for_status()
        data = resp.json()
        
        return JobInfo(
            job_id=data['job_id'],
            status=data['status'],
            job_type=data['job_type'],
            priority=data['priority'],
            created_at=data['created_at'],
            progress_percent=data.get('progress_percent', 0),
            message=data.get('status_message', '')
        )
    
    def get_result(self, job_id: str) -> Dict[str, Any]:
        """Get job result (if completed)"""
        try:
            resp = self.session.get(f"{self.server_url}/api/v1/jobs/{job_id}/result")
            resp.raise_for_status()
            return resp.json()
        except requests.HTTPError as e:
            if e.response.status_code == 202:
                return {'status': 'processing', 'message': e.response.json().get('detail')}
            raise
    
    def list_jobs(self, status: Optional[str] = None, limit: int = 50) -> List[JobInfo]:
        """List jobs"""
        params = {"limit": limit}
        if status:
            params["status"] = status.lower()
        
        resp = self.session.get(f"{self.server_url}/api/v1/jobs", params=params)
        resp.raise_for_status()
        data = resp.json()
        
        return [
            JobInfo(
                job_id=j['job_id'],
                status=j['status'],
                job_type=j['job_type'],
                priority=j['priority'],
                created_at=j['created_at'],
                progress_percent=j.get('progress_percent', 0),
                message=j.get('status_message', '')
            )
            for j in data
        ]
    
    def wait_for_result(self, job_id: str, timeout: int = 3600, 
                       check_interval: int = 5) -> Dict[str, Any]:
        """Wait for job to complete and return result"""
        start_time = time.time()
        
        logger.info(f"⏳ Waiting for job {job_id}...")
        
        while True:
            elapsed = time.time() - start_time
            if elapsed > timeout:
                raise TimeoutError(f"Job {job_id} exceeded timeout of {timeout}s")
            
            status = self.get_status(job_id)
            
            if status.status == 'completed':
                logger.info(f"✅ Job {job_id} completed!")
                return self.get_result(job_id)
            
            elif status.status == 'failed':
                result = self.get_result(job_id)
                error = result.get('error', 'Unknown error')
                logger.error(f"❌ Job {job_id} failed: {error}")
                raise RuntimeError(f"Job failed: {error}")
            
            else:
                logger.info(f"  Status: {status.status} ({status.progress_percent}%) | {status.message}")
                time.sleep(check_interval)
    
    def cancel_job(self, job_id: str) -> bool:
        """Cancel pending job (not yet implemented on server)"""
        logger.info(f"⚠️  Job cancellation not yet implemented")
        return False
    
    # ==================== SERVER STATS ====================
    
    def get_stats(self) -> Dict[str, Any]:
        """Get server statistics"""
        resp = self.session.get(f"{self.server_url}/stats")
        resp.raise_for_status()
        return resp.json()
    
    def get_workers(self) -> Dict[str, Any]:
        """Get list of registered workers"""
        resp = self.session.get(f"{self.server_url}/api/v1/workers")
        resp.raise_for_status()
        return resp.json()
    
    # ==================== HELPERS ====================
    
    def print_status(self, job_id: str):
        """Pretty print job status"""
        status = self.get_status(job_id)
        print(f"\n{'='*60}")
        print(f"Job ID:      {status.job_id}")
        print(f"Type:        {status.job_type}")
        print(f"Status:      {status.status.upper()}")
        print(f"Priority:    {status.priority}")
        print(f"Progress:    {status.progress_percent}%")
        print(f"Message:     {status.message}")
        print(f"Created:     {status.created_at}")
        print(f"{'='*60}\n")
    
    def print_stats(self):
        """Pretty print server stats"""
        stats = self.get_stats()
        print(f"\n{'='*60}")
        print(f"🚀 GPU Orchestration Server Statistics")
        print(f"{'='*60}")
        print(f"Total Jobs:     {stats['total_jobs']}")
        print(f"Pending:        {stats['pending']}")
        print(f"Queued:         {stats['queued']}")
        print(f"Processing:     {stats['processing']}")
        print(f"Completed:      {stats['completed']}")
        print(f"Failed:         {stats['failed']}")
        print(f"Workers Online: {stats.get('workers_online', 0)}")
        print(f"Timestamp:      {stats.get('timestamp')}")
        print(f"{'='*60}\n")


# ==================== CLI USAGE ====================

if __name__ == "__main__":
    import sys
    
    client = GPUClient()
    
    if len(sys.argv) < 2:
        print("Usage: python client.py [command] [args]")
        print("\nCommands:")
        print("  status <job_id>       - Check job status")
        print("  result <job_id>       - Get job result")
        print("  list [status]         - List jobs")
        print("  stats                 - View server stats")
        print("  workers               - List workers")
        sys.exit(1)
    
    cmd = sys.argv[1]
    
    if cmd == "status" and len(sys.argv) > 2:
        client.print_status(sys.argv[2])
    elif cmd == "result" and len(sys.argv) > 2:
        result = client.get_result(sys.argv[2])
        print(json.dumps(result, indent=2))
    elif cmd == "list":
        status_filter = sys.argv[2] if len(sys.argv) > 2 else None
        jobs = client.list_jobs(status=status_filter)
        for job in jobs:
            print(f"{job.job_id:12s} {job.job_type:10s} {job.status:12s} {job.progress_percent:3d}% {job.message}")
    elif cmd == "stats":
        client.print_stats()
    elif cmd == "workers":
        workers = client.get_workers()
        print(json.dumps(workers, indent=2))
    else:
        print(f"Unknown command: {cmd}")
