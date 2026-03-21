"""
Integration wrapper for gitsec-agent
Add GPU-accelerated tasks to your existing workflow
"""

import json
import os
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)


class GitsecGPUIntegration:
    """
    Integrate GPU orchestration into gitsec-agent workflow
    
    Usage:
        gpu_agent = GitsecGPUIntegration()
        job_id = gpu_agent.enrich_with_embeddings("output/github_data.json")
        result = gpu_agent.wait_and_save(job_id)
    """
    
    def __init__(self, server_url: str = "http://localhost:8000"):
        """Initialize GPU integration"""
        try:
            from gpu_orchestration.client import GPUClient
            self.client = GPUClient(server_url=server_url)
            self.available = True
            logger.info(f"✅ GPU orchestration available at {server_url}")
        except Exception as e:
            self.available = False
            logger.warning(f"⚠️  GPU orchestration not available: {e}")
    
    def enrich_with_embeddings(self, json_path: str, output_path: str) -> Optional[str]:
        """
        Add semantic embeddings to repository descriptions
        
        Args:
            json_path: Path to raw GitHub data JSON
            output_path: Where to save enriched data
        
        Returns:
            Job ID if submitted, None if GPU unavailable
        """
        if not self.available:
            logger.warning("GPU service not available, skipping enrichment")
            return None
        
        logger.info(f"📥 Loading data from {json_path}")
        with open(json_path) as f:
            data = json.load(f)
        
        repos = data.get('repositories', [])
        descriptions = [r.get('description', '') for r in repos]
        
        logger.info(f"📤 Submitting {len(descriptions)} descriptions for embedding on GPU")
        job_id = self.client.embed_texts(descriptions, wait=False)
        
        # Store mapping for later retrieval
        temp_dir = os.path.dirname(output_path)
        os.makedirs(temp_dir, exist_ok=True)
        
        with open(f"{temp_dir}/.embedding_job_{job_id}.json", "w") as f:
            json.dump({
                'job_id': job_id,
                'input_path': json_path,
                'output_path': output_path,
                'repo_count': len(repos)
            }, f)
        
        logger.info(f"   Job ID: {job_id}")
        return job_id
    
    def run_foundation_pipeline(self, json_path: str, domain: str) -> Optional[str]:
        """
        Run full foundation pipeline analysis on GPU
        
        Args:
            json_path: Path to GitHub data JSON
            domain: Domain category (cybersecurity, AI/ML, DevOps, etc)
        
        Returns:
            Job ID if submitted, None if GPU unavailable
        """
        if not self.available:
            logger.warning("GPU service not available, skipping pipeline")
            return None
        
        logger.info(f"📥 Loading data from {json_path}")
        with open(json_path) as f:
            data = json.load(f)
        
        logger.info(f"📤 Submitting foundation pipeline to GPU (domain: {domain})")
        job_id = self.client.run_foundation_pipeline(data, domain, wait=False)
        
        logger.info(f"   Job ID: {job_id}")
        return job_id
    
    def cluster_repositories(self, json_path: str, method: str = "hdbscan") -> Optional[str]:
        """
        Cluster repositories using GPU
        
        Args:
            json_path: Path to GitHub data JSON
            method: Clustering method (hdbscan, kmeans)
        
        Returns:
            Job ID if submitted
        """
        if not self.available:
            logger.warning("GPU service not available, skipping clustering")
            return None
        
        # Load embeddings or features from json
        # This would require feature extraction first
        logger.info(f"⚠️  Feature extraction for clustering not yet implemented")
        return None
    
    def wait_and_save(self, job_id: str, output_path: str, timeout: int = 3600) -> bool:
        """
        Wait for job completion and save results
        
        Args:
            job_id: Job ID to monitor
            output_path: Where to save results
            timeout: Max wait time in seconds
        
        Returns:
            True if successful, False if failed
        """
        if not self.available:
            return False
        
        logger.info(f"⏳ Waiting for job {job_id} to complete (timeout: {timeout}s)...")
        
        try:
            result = self.client.wait_for_result(job_id, timeout=timeout)
            
            logger.info(f"✅ Job completed!")
            logger.info(f"   Execution time: {result['execution_time_seconds']:.2f}s")
            
            # Save results
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            with open(output_path, 'w') as f:
                json.dump(result, f, indent=2)
            
            logger.info(f"💾 Results saved to {output_path}")
            return True
        
        except TimeoutError:
            logger.error(f"❌ Job {job_id} timed out after {timeout}s")
            return False
        except Exception as e:
            logger.error(f"❌ Job {job_id} failed: {e}")
            return False
    
    def get_status(self, job_id: str):
        """Get job status"""
        if not self.available:
            return None
        
        status = self.client.get_status(job_id)
        logger.info(f"Job {job_id}: {status.status} ({status.progress_percent}%)")
        return status
    
    def get_result(self, job_id: str):
        """Get job result"""
        if not self.available:
            return None
        
        return self.client.get_result(job_id)
    
    def print_status(self):
        """Print server status"""
        if not self.available:
            logger.info("GPU service not available")
            return
        
        self.client.print_stats()


# ==================== CLI INTEGRATION ====================

def add_gpu_commands_to_main(main_parser):
    """Add GPU commands to main CLI parser"""
    gpu_subparsers = main_parser.add_subparsers(dest='gpu_command', help='GPU orchestration commands')
    
    # Embedding subcommand
    embed_parser = gpu_subparsers.add_parser('gpu-embed', help='Embed descriptions on GPU')
    embed_parser.add_argument('--input', required=True, help='Input JSON path')
    embed_parser.add_argument('--output', required=True, help='Output path for embeddings')
    embed_parser.add_argument('--wait', action='store_true', help='Wait for completion')
    
    # Pipeline subcommand
    pipeline_parser = gpu_subparsers.add_parser('gpu-pipeline', help='Run foundation pipeline on GPU')
    pipeline_parser.add_argument('--input', required=True, help='Input JSON path')
    pipeline_parser.add_argument('--domain', required=True, help='Domain category')
    pipeline_parser.add_argument('--wait', action='store_true', help='Wait for completion')
    
    # Status subcommand
    status_parser = gpu_subparsers.add_parser('gpu-status', help='Check GPU job status')
    status_parser.add_argument('job_id', help='Job ID to check')
    
    return gpu_subparsers


# ==================== EXAMPLE WORKFLOW ====================

if __name__ == "__main__":
    import sys
    
    # Initialize
    gpu = GitsecGPUIntegration()
    
    if not gpu.available:
        print("GPU service not running. Start server with:")
        print("  python -m gpu_orchestration.server")
        sys.exit(1)
    
    # Example: Run embedding job
    if len(sys.argv) > 1:
        cmd = sys.argv[1]
        
        if cmd == "embed":
            job_id = gpu.enrich_with_embeddings(
                json_path="output/github_security_intelligence.json",
                output_path="output/embeddings.json"
            )
            
            if gpu.wait_and_save(job_id, "output/embeddings_result.json"):
                print("✅ Embeddings complete")
            else:
                print("❌ Embedding failed")
        
        elif cmd == "pipeline":
            job_id = gpu.run_foundation_pipeline(
                json_path="output/github_security_intelligence.json",
                domain="cybersecurity"
            )
            
            if gpu.wait_and_save(job_id, "output/pipeline_result.json"):
                print("✅ Pipeline complete")
            else:
                print("❌ Pipeline failed")
        
        elif cmd == "status":
            gpu.print_status()
    else:
        print("Usage: python gpu_integration.py [embed|pipeline|status]")
