# GPU Orchestration System

Distributed GPU computing for gitsec-agent. Offload heavy ML tasks (embeddings, clustering, foundations pipeline) from your local machine to cloud GPUs (Colab, RunPod, etc).

## Architecture

```
┌─────────────────────┐
│  VS Code (Local)    │
│   GPUClient         │ ◄──── submit jobs, check status
└──────────┬──────────┘
           │ HTTP/REST
           ▼
┌─────────────────────────────────────────────┐
│  FastAPI Server (Local or Micro-server)     │
│  • Job Queue Management                      │
│  • Result Storage                            │
│  • Worker Registry                           │
│  • REST API Endpoints                        │
└──────────┬──────────────────┬────────────────┘
           │ polling          │ polling
           ▼                   ▼
    ┌─────────────┐    ┌──────────────┐
    │ Colab GPU   │    │ RunPod GPU   │
    │ Worker      │    │ Worker       │
    └─────────────┘    └──────────────┘
           │ process
           ▼
    ┌─────────────────┐
    │ GPU Tasks:      │
    │ • Embeddings    │
    │ • Clustering    │
    │ • Pipelines     │
    └─────────────────┘
```

## Quick Start

### 1. Install Orchestration System

```bash
cd gpu_orchestration
pip install -r requirements.txt
```

### 2. Start FastAPI Server (Local)

```bash
# Terminal 1: Start server
python -m gpu_orchestration.server
# Server runs at http://localhost:8000
```

### 3. Setup Colab Worker

1. Open Google Colab
2. Create new notebook or load `gpu_orchestration/colab/worker_notebook.py`
3. Set environment variables:
   ```python
   import os
   os.environ["GPU_SERVER_URL"] = "http://your-server:8000"
   os.environ["WORKER_ID"] = "colab-worker-1"
   os.environ["GPU_TYPE"] = "T4"
   ```
4. Run worker startup cell to begin polling

### 4. Submit Jobs from VS Code

```python
from gpu_orchestration.client import GPUClient

# Initialize client
client = GPUClient(server_url="http://localhost:8000")

# Submit embedding job
job_id = client.embed_texts(
    texts=["Hello world", "GPU computing"],
    wait=False  # Don't block, poll later
)
print(f"Job ID: {job_id}")

# Check status
status = client.get_status(job_id)
print(f"Status: {status.status} ({status.progress_percent}%)")

# Get result when ready
result = client.get_result(job_id)
print(result["embeddings"])
```

## API Reference

### Server Endpoints

#### Submit Jobs
- `POST /api/v1/jobs/submit` - Generic job submission
- `POST /api/v1/jobs/embedding` - Submit embedding job
- `POST /api/v1/jobs/clustering` - Submit clustering job
- `POST /api/v1/jobs/foundation-pipeline` - Submit pipeline job

#### Job Management
- `GET /api/v1/jobs/{job_id}/status` - Get job status (% complete, etc)
- `GET /api/v1/jobs/{job_id}/result` - Get result (blocks until ready or fails)
- `GET /api/v1/jobs` - List all jobs
- `GET /stats` - Server statistics

#### Worker Management
- `POST /api/v1/workers/register` - Worker registration
- `GET /api/v1/workers/dequeue/{worker_id}` - Worker polls for next job
- `POST /api/v1/workers/{worker_id}/heartbeat` - Worker health check
- `GET /api/v1/workers` - List all workers

### Python Client

```python
from gpu_orchestration.client import GPUClient

client = GPUClient(server_url="http://localhost:8000")

# Embedding
job_id = client.embed_texts(["text1", "text2"], wait=True)
result = client.get_result(job_id)

# Clustering
job_id = client.cluster_features(features, method="hdbscan", wait=True)

# Foundation Pipeline
job_id = client.run_foundation_pipeline(
    json_data=repos_data,
    domain="cybersecurity",
    wait=False
)

# Monitor
client.print_stats()
client.print_status(job_id)

# Wait for completion
result = client.wait_for_result(job_id, timeout=3600)
```

## Deployment Options

### Option 1: Local Server + Colab Workers (Recommended for Dev)

**Server Setup:**
```bash
# Terminal on local machine
python -m gpu_orchestration.server --host 0.0.0.0 --port 8000
```

**Expose to Internet (for Colab):**
```bash
# Install ngrok: https://ngrok.com/
ngrok http 8000
# Get public URL: https://xxxx-xx-xxx-xxx-xx.ngrok-free.app
```

**Colab:**
```python
# Set public server URL
os.environ["GPU_SERVER_URL"] = "https://xxxx-xx-xxx-xxx-xx.ngrok-free.app"
```

### Option 2: Cloud Server + Multiple Workers

**AWS/GCP Setup:**
```bash
# Deploy FastAPI server to small instance
# EC2 t3.micro, Cloud Run, etc

docker build -f Dockerfile.server -t gpu-server .
docker run -p 8000:8000 gpu-server
```

**RunPod Workers:**
- Create RunPod serverless endpoints
- Deploy worker to multiple pods
- Each pod polls for jobs independently

### Option 3: Kubernetes Cluster

```yaml
# See kubernetes/ directory for full setup
# Includes:
# - Server deployment
# - Worker DaemonSet
# - Persistent storage for job queue
```

## Job Types and Payloads

### Embedding Job
```python
{
    "texts": ["text1", "text2"],          # Required
    "model": "all-MiniLM-L6-v2",         # Optional
    "batch_size": 32                      # Optional
}
```

Result:
```json
{
    "embeddings": [[...], [...]],
    "model": "all-MiniLM-L6-v2",
    "text_count": 2,
    "embedding_dim": 384
}
```

### Clustering Job
```python
{
    "features": [[...], [...]],           # Required
    "method": "hdbscan",                  # "hdbscan" or "kmeans"
    "min_cluster_size": 2,                # For HDBSCAN
    "n_clusters": 5                       # For KMeans
}
```

Result:
```json
{
    "labels": [0, 1, 0],
    "method": "hdbscan",
    "n_clusters": 2,
    "n_noise": 0
}
```

### Foundation Pipeline Job
```python
{
    "json_data": {...},                   # Full repo data from collector
    "domain": "cybersecurity",
    "user_metadata": {...}  # Optional
}
```

## Monitoring and Debugging

### Check Server Status
```bash
# Option 1: Python client
python -c "from gpu_orchestration.client import GPUClient; c = GPUClient(); c.print_stats()"

# Option 2: Direct HTTP
curl http://localhost:8000/stats

# Option 3: Web Dashboard
open http://localhost:8000/dashboard
```

### List Jobs
```bash
python -m gpu_orchestration.client list
python -m gpu_orchestration.client list completed
python -m gpu_orchestration.client list failed
```

### View Specific Job
```bash
python -m gpu_orchestration.client status job_id_here
python -m gpu_orchestration.client result job_id_here
```

### View Workers
```bash
python -m gpu_orchestration.client workers
```

## Integration with gitsec-agent

### Example: Run Foundation Pipeline via GPU

```python
# In your main.py or Jupyter notebook
from gpu_orchestration.client import GPUClient
import json

# Load raw data
with open("output/github_security_intelligence.json") as f:
    repo_data = json.load(f)

# Send to GPU worker
client = GPUClient()
job_id = client.run_foundation_pipeline(
    json_data=repo_data,
    domain="cybersecurity",
    wait=True,  # Block until complete
    timeout=7200  # 2 hours max
)

# Get enriched results
result = client.get_result(job_id)
```

### Example: Batch Embed Descriptions

```python
# Get all repository descriptions
descriptions = [repo['description'] for repo in repos]

# Batch embed on GPU
client = GPUClient()
job_id = client.embed_texts(descriptions, wait=False)

# Poll in background
while True:
    status = client.get_status(job_id)
    if status.status == "completed":
        embeddings = client.get_result(job_id)["embeddings"]
        break
    time.sleep(5)
```

## Configuration

Environment variables:

```bash
# Server
export HOST=0.0.0.0
export PORT=8000
export QUEUE_STORAGE_DIR=./gpu_orchestration/storage
export RELOAD=false

# Worker
export GPU_SERVER_URL=http://localhost:8000
export WORKER_ID=colab-worker-1
export GPU_TYPE=T4
```

Or create `.env` file:
```
GPU_SERVER_URL=http://localhost:8000
WORKER_ID=colab-worker-1
GPU_TYPE=T4
```

## Troubleshooting

### Worker Can't Connect to Server
- Check server is running: `curl http://localhost:8000/health`
- If using ngrok, verify public URL is correct
- Check firewall rules allow connections
- Enable CORS on server (already enabled in fastapi app)

### Jobs Stuck in "QUEUED"
- Verify worker is running and registered
- Check worker logs: `curl http://localhost:8000/api/v1/workers`
- Ensure worker supports job type

### Timeouts
- Increase `timeout_seconds` when submitting job
- Check worker isn't overloaded: `client.get_stats()`
- Verify GPU memory availability

### Memory Errors on Colab
- Reduce batch_size in embedding jobs
- Use `tensorflow` backend for sentence-transformers
- Clear GPU cache between jobs

## Performance Tips

1. **Batch Operations**: Send multiple texts/features in single job rather than individual requests
2. **Priority Levels**: Use `CRITICAL` for urgent tasks, `LOW` for background work
3. **Worker Scale**: Run multiple Colab notebooks concurrently for parallelism
4. **Caching**: Server caches models between jobs, first job is slowest
5. **Connection**: Use persistent server for multiple jobs (don't restart between tasks)

## Advanced Usage

### Custom Job Processors

Extend `JobProcessor` class:

```python
from gpu_orchestration.colab.gpu_worker import JobProcessor

class CustomProcessor(JobProcessor):
    def process(self, payload):
        # Your GPU code here
        result = perform_gpu_task(payload['data'])
        return result

# Register in worker
worker.processors['custom'] = CustomProcessor()
```

### Webhook Notifications

Get notified when job completes:

```python
client.submit_embedding_job(
    texts=data,
    callback_url="https://your-webhook-endpoint.com/job-complete"
)

# Server will POST result to this URL when done
```

### Persistent Result Storage

Jobs are stored in `gpu_orchestration/storage/`:
- `jobs/` - Job metadata
- `results/` - Job results
- `queue/` - Pending job queue

For production, migrate to:
- PostgreSQL/MySQL for metadata
- S3/GCS for large results
- Redis for queue

## License

Part of gitsec-agent project
