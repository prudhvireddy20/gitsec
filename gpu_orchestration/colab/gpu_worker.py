"""
GPU Worker for Colab/RunPod
Polls server for jobs and processes them
"""

import requests
import json
import time
import traceback
from typing import Optional, Dict, Any
import logging
from abc import ABC, abstractmethod

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class JobProcessor(ABC):
    """Abstract base for job processors"""
    
    @abstractmethod
    def process(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Process job and return result"""
        pass


class EmbeddingProcessor(JobProcessor):
    """Process embedding jobs"""
    
    def __init__(self):
        try:
            from sentence_transformers import SentenceTransformer
            self.model = None
            self.model_name = None
        except ImportError:
            logger.error("sentence-transformers not installed")
    
    def process(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Generate embeddings for texts"""
        texts = payload['texts']
        model_name = payload.get('model', 'all-MiniLM-L6-v2')
        batch_size = payload.get('batch_size', 32)
        
        # Load model if not cached
        if self.model_name != model_name:
            logger.info(f"Loading model: {model_name}")
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer(model_name)
            self.model_name = model_name
        
        # Generate embeddings
        logger.info(f"Embedding {len(texts)} texts...")
        embeddings = self.model.encode(texts, batch_size=batch_size, show_progress_bar=True)
        
        return {
            'embeddings': embeddings.tolist(),
            'model': model_name,
            'text_count': len(texts),
            'embedding_dim': embeddings.shape[1]
        }


class ClusteringProcessor(JobProcessor):
    """Process clustering jobs"""
    
    def process(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Cluster feature vectors"""
        import numpy as np
        
        features = np.array(payload['features'])
        method = payload.get('method', 'hdbscan')
        
        logger.info(f"Clustering {len(features)} samples using {method}...")
        
        if method == 'hdbscan':
            return self._hdbscan_cluster(features, payload)
        elif method == 'kmeans':
            return self._kmeans_cluster(features, payload)
        else:
            raise ValueError(f"Unknown clustering method: {method}")
    
    def _hdbscan_cluster(self, features, payload):
        """Cluster with HDBSCAN"""
        import hdbscan
        
        min_cluster_size = payload.get('min_cluster_size', 2)
        
        clusterer = hdbscan.HDBSCAN(min_cluster_size=min_cluster_size, metric='euclidean')
        labels = clusterer.fit_predict(features)
        
        n_clusters = len(set(labels)) - (1 if -1 in labels else 0)
        n_noise = list(labels).count(-1)
        
        return {
            'labels': labels.tolist(),
            'method': 'hdbscan',
            'n_clusters': int(n_clusters),
            'n_noise': int(n_noise),
            'n_samples': len(features)
        }
    
    def _kmeans_cluster(self, features, payload):
        """Cluster with KMeans"""
        from sklearn.cluster import KMeans
        
        n_clusters = payload.get('n_clusters', 5)
        
        km = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        labels = km.fit_predict(features)
        
        return {
            'labels': labels.tolist(),
            'method': 'kmeans',
            'n_clusters': int(n_clusters),
            'centroids': km.cluster_centers_.tolist(),
            'n_samples': len(features)
        }


class FoundationPipelineProcessor(JobProcessor):
    """Process foundation pipeline jobs"""
    
    def process(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Run foundation pipeline on repository data"""
        import sys
        import pandas as pd
        import numpy as np
        
        json_data = payload['json_data']
        domain = payload['domain']
        
        logger.info(f"Running foundation pipeline for domain: {domain}")
        logger.info(f"Processing {len(json_data.get('repositories', []))} repositories...")
        
        # This is a simplified version - in production, you'd run the full notebook
        # For now, return basic analysis
        repos = json_data.get('repositories', [])
        
        result = {
            'domain': domain,
            'total_repositories': len(repos),
            'timestamp': str(pd.Timestamp.now()),
            'status': 'pipeline_would_run_here',
            'message': 'Full foundation pipeline execution requires notebook environment'
        }
        
        return result


class GPUWorker:
    """GPU Worker that processes jobs from server"""
    
    def __init__(self, server_url: str, worker_id: str, gpu_type: str = "gpu"):
        self.server_url = server_url.rstrip("/")
        self.worker_id = worker_id
        self.gpu_type = gpu_type
        self.session = requests.Session()
        self.jobs_completed = 0
        
        # Initialize processors
        self.processors = {
            'embedding': EmbeddingProcessor(),
            'clustering': ClusteringProcessor(),
            'foundation_pipeline': FoundationPipelineProcessor(),
        }
        
        self._register()
    
    def _register(self):
        """Register worker with server"""
        payload = {
            'worker_id': self.worker_id,
            'gpu_type': self.gpu_type,
            'max_concurrent_jobs': 1,
            'supported_job_types': list(self.processors.keys())
        }
        
        try:
            resp = self.session.post(f"{self.server_url}/api/v1/workers/register", json=payload)
            resp.raise_for_status()
            logger.info(f"✅ Worker registered: {self.worker_id} ({self.gpu_type})")
        except Exception as e:
            logger.error(f"❌ Failed to register: {e}")
            logger.info("   Is the server running? Start with: python -m gpu_orchestration.server")
    
    def run(self, poll_interval: int = 5):
        """Main worker loop - poll for jobs and process"""
        logger.info(f"🚀 Worker started. Polling at {self.server_url}")
        logger.info(f"   Worker ID: {self.worker_id}")
        logger.info(f"   GPU Type: {self.gpu_type}")
        
        try:
            while True:
                self._heartbeat()
                
                # Poll for next job
                job_data = self._dequeue_job()
                
                if job_data and job_data.get('job_id'):
                    self._process_job(job_data)
                else:
                    logger.debug(f"No jobs available, sleeping {poll_interval}s...")
                    time.sleep(poll_interval)
        
        except KeyboardInterrupt:
            logger.info("\n🛑 Worker stopped")
        except Exception as e:
            logger.error(f"💥 Worker error: {e}")
            traceback.print_exc()
    
    def _dequeue_job(self) -> Optional[Dict[str, Any]]:
        """Poll server for next job"""
        try:
            resp = self.session.get(
                f"{self.server_url}/api/v1/workers/dequeue/{self.worker_id}",
                timeout=10
            )
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            logger.error(f"❌ Failed to dequeue: {e}")
            return None
    
    def _process_job(self, job_data: Dict[str, Any]):
        """Process a single job"""
        job_id = job_data['job_id']
        job_type = job_data['job_type']
        payload = job_data['payload']
        
        logger.info(f"📦 Processing job {job_id} (type: {job_type})")
        
        try:
            # Report progress
            self._report_progress(job_id, 10, "Starting processing")
            
            # Get processor
            processor = self.processors.get(job_type)
            if not processor:
                raise ValueError(f"Unknown job type: {job_type}")
            
            # Process
            start_time = time.time()
            result = processor.process(payload)
            execution_time = time.time() - start_time
            
            # Report completion
            self._report_completion(job_id, result, execution_time)
            
            self.jobs_completed += 1
            logger.info(f"✅ Job {job_id} completed in {execution_time:.2f}s")
        
        except Exception as e:
            logger.error(f"❌ Job {job_id} failed: {e}")
            traceback.print_exc()
            execution_time = time.time() - start_time
            self._report_failure(job_id, str(e), execution_time)
    
    def _report_progress(self, job_id: str, progress: int, message: str):
        """Report job progress"""
        try:
            resp = self.session.post(
                f"{self.server_url}/api/v1/jobs/{job_id}/progress",
                params={'progress': progress, 'message': message},
                timeout=5
            )
            resp.raise_for_status()
        except Exception as e:
            logger.warning(f"⚠️  Failed to report progress: {e}")
    
    def _report_completion(self, job_id: str, result: Dict[str, Any], execution_time: float):
        """Report successful completion"""
        try:
            resp = self.session.post(
                f"{self.server_url}/api/v1/jobs/{job_id}/complete",
                json={'result': result, 'execution_time_seconds': execution_time},
                timeout=10
            )
            resp.raise_for_status()
        except Exception as e:
            logger.error(f"❌ Failed to report completion: {e}")
    
    def _report_failure(self, job_id: str, error: str, execution_time: float):
        """Report failure"""
        try:
            resp = self.session.post(
                f"{self.server_url}/api/v1/jobs/{job_id}/fail",
                json={'error': error, 'execution_time_seconds': execution_time},
                timeout=10
            )
            resp.raise_for_status()
        except Exception as e:
            logger.error(f"❌ Failed to report failure: {e}")
    
    def _heartbeat(self):
        """Send worker heartbeat"""
        try:
            payload = {
                'worker_id': self.worker_id,
                'status': 'healthy',
                'jobs_completed': self.jobs_completed
            }
            self.session.post(
                f"{self.server_url}/api/v1/workers/{self.worker_id}/heartbeat",
                json=payload,
                timeout=5
            )
        except Exception as e:
            logger.debug(f"⚠️  Heartbeat failed: {e}")


# ==================== COLAB NOTEBOOK ENTRY ====================

if __name__ == "__main__":
    import os
    
    server_url = os.getenv("GPU_SERVER_URL", "http://localhost:8000")
    worker_id = os.getenv("WORKER_ID", "colab-gpu-1")
    gpu_type = os.getenv("GPU_TYPE", "T4")
    
    worker = GPUWorker(server_url, worker_id, gpu_type)
    worker.run()
