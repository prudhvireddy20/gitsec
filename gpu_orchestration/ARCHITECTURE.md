# GPU Orchestration System Architecture

## System Overview

```
                        ARCHITECTURE DIAGRAM
                        
┌────────────────────────────────────────────────────────────┐
│                    VS CODE (Local Development)             │
│                                                              │
│  Python Scripts / Jupyter Notebooks                        │
│  ┌────────────────────────────────────────────────┐        │
│  │  from gpu_orchestration.client import GPUClient│        │
│  │  client = GPUClient()                         │        │
│  │  job_id = client.embed_texts(texts)           │        │
│  └────────────────────────────────────────────────┘        │
└─────────────────────┬──────────────────────────────────────┘
                      │
                      │ HTTP/REST
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                  FASTAPI SERVER                             │
│          (Local machine or Micro-instance)                  │
│                                                              │
│  Port 8000 (http://localhost:8000)                         │
│  ┌───────────────────────────────────────────────┐         │
│  │  FastAPI Application                         │         │
│  │  • Job Queue Management                      │         │
│  │  • Worker Registry                           │         │
│  │  • Result Storage                            │         │
│  │  • Job Scheduling                            │         │
│  │  • Health Monitoring                         │         │
│  └───────────────────────────────────────────────┘         │
│                                                              │
│  Storage Layer (File-based, upgradeable to SQL/Redis)      │
│  ├── jobs/          (Job metadata)                         │
│  ├── results/       (Job results)                          │
│  └── queue/         (Pending queue markers)                │
└─────────────────────┬──────────────────────────────────────┘
                      │
                 ┌────┴────────────────────┐
                 │                         │
                 │ Polling (HTTP)         │ Polling (HTTP)
                 ▼                         ▼
        ┌──────────────────┐      ┌──────────────────┐
        │  GOOGLE COLAB    │      │   RUNPOD GPU     │
        │  GPU WORKER 1    │      │   WORKER 2       │
        │                  │      │                  │
        │  T4/A100 GPU     │      │ RTX 4090 / A100  │
        │  Python 3.9+     │      │ Python 3.9+      │
        │  Process Jobs    │      │ Process Jobs     │
        └──────────────────┘      └──────────────────┘
                 │                         │
                 └────────────┬────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │  GPU TASKS       │
                    │                  │
                    │ • Embeddings     │
                    │ • Clustering     │
                    │ • Pipelines      │
                    │ • ML Models      │
                    └──────────────────┘
```

## Data Flow

### 1. Job Submission Flow
```
User submits job
        │
        ├─➜ GPUClient.embed_texts()
        │   └─➜ POST /api/v1/jobs/submit
        │
        ├─➜ Server receives
        │   ├─ Validates payload
        │   ├─ Generates job_id
        │   ├─ Saves to jobs/JOB_ID.json
        │   ├─ Adds to queue/JOB_ID.queue
        │   └─ Returns job_id
        │
        └─➜ User gets job_id
            (can check status anytime)
```

### 2. Job Processing Flow
```
Worker polls
        │
        ├─➜ GET /api/v1/workers/dequeue/WORKER_ID
        │   └─ Server returns next job
        │
        ├─➜ Worker processes
        │   ├─ POST /api/v1/jobs/{job_id}/progress (updates %)
        │   ├─ Runs GPU computation
        │   ├─ Generates results
        │   └─ POST /api/v1/jobs/{job_id}/heartbeat
        │
        ├─➜ Job completes
        │   ├─ POST /api/v1/jobs/{job_id}/complete
        │   └─ Saves result in results/JOB_ID.json
        │
        └─➜ User retrieves
            ├─ GET /api/v1/jobs/{job_id}/status
            └─ GET /api/v1/jobs/{job_id}/result
```

## Component Breakdown

### GPUClient (Your Code ← No GPU Needed)
```
gpu_orchestration/client/gpu_client.py

Features:
✓ Submit tasks (no GPU required)
✓ Monitor progress
✓ Retrieve results
✓ Manage job lifecycle
✓ CLI tools

Methods:
• embed_texts(texts, model, wait)
• cluster_features(features, method, wait)
• run_foundation_pipeline(data, domain, wait)
• get_status(job_id)
• get_result(job_id)
• wait_for_result(job_id, timeout)
• list_jobs(status, limit)
• get_stats()
```

### FastAPI Server (Lightweight Coordinator)
```
gpu_orchestration/server/

Structure:
├── main.py          (FastAPI app + routes)
├── models.py        (Pydantic request/response models)
├── queue.py         (Job queue + file storage)

Responsibilities:
✓ Receive job submissions
✓ Queue management
✓ Worker coordination
✓ Result storage
✓ Health monitoring

Requirements:
• Python 3.8+
• FastAPI
• Uvicorn
• ~50MB RAM
```

### GPU Worker (Runs on GPU)
```
gpu_orchestration/colab/gpu_worker.py

Features:
✓ Poll for jobs
✓ Process embeddings (Sentence-Transformers)
✓ Clustering (HDBSCAN/KMeans)
✓ Pipeline execution
✓ Report progress & heartbeat

Environment:
• Google Colab (free)
• RunPod (paid GPU)
• Any GPU machine

Frameworks:
• PyTorch (for embeddings)
• Scikit-learn (for clustering)
• Pandas (data processing)
```

## Key Concepts

### Job Status Machine
```
PENDING ──► QUEUED ──► PROCESSING ──► COMPLETED
                  │                    ↓
                  └────► FAILED ◄──────┘
                         │
                         └─► (error details)
```

### Priority Levels
```
CRITICAL  → Process immediately (top of queue)
HIGH      → Process soon
MEDIUM    → Normal priority (default)
LOW       → Process when idle
```

### Job Types
```
embedding              → Semantic embeddings (Sentence-Transformers)
clustering            → Vector clustering (HDBSCAN/KMeans)
classification        → Zero-shot classification
entity_extraction     → Extract entities from text
foundation_pipeline   → Full analysis pipeline
```

## Storage Layer

### File Structure
```
gpu_orchestration/storage/
│
├── jobs/                           # Job metadata
│   ├── job_001abc.json            # Job definition
│   ├── job_002def.json
│   └── ...
│
├── results/                        # Job results
│   ├── job_001abc.json            # Result data
│   ├── job_002def.json
│   └── ...
│
└── queue/                          # Active queue
    ├── job_003ghi.queue           # Marker file
    ├── job_004jkl.queue
    └── ...
```

### Future Upgrades
```
File JSON       ──► PostgreSQL
Local QUEUE     ──► Redis/RabbitMQ
Local Results   ──► S3/GCS
```

## Deployment Models

### Model 1: Local Development (Current)
```
Your Machine:
├── VS Code
├── FastAPI Server (port 8000)
└── Python Client

+ Colab Worker (with ngrok tunnel)
```

### Model 2: Local Server + Cloud Workers
```
Your Machine:          Cloud:
├── VS Code            ├── Colab
├── FastAPI            ├── RunPod
└── Storage            ├── EC2 GPU
                       └── GCP GPU
```

### Model 3: Cloud Everything
```
Cloud Infrastructure:
├── FastAPI Server (Lambda/Cloud Run)
├── Storage (S3/GCS/Cloud SQL)
├── Multiple GPU Workers
└── Load Balancer
```

## Security Considerations

### Current (Development Mode)
- No authentication
- Local HTTP
- Public ngrok tunnels ⚠️

### Production Recommendations
- Add JWT authentication
- Use HTTPS/SSL
- Rate limiting per worker
- API keys for clients
- VPN for server access
- Signed result verification

## Performance Characteristics

### Typical Job Times (GPU Server)

| Task | Data Size | Execution Time | Notes |
|------|-----------|-----------------|-------|
| Embed 100 texts | 100 KB | 2-3 sec | Cold start slower |
| Embed 1000 texts | 1 MB | 5-8 sec | Batched |
| Cluster 1000 pts | 100 KB | 1-2 sec | HDBSCAN |
| Foundation Pipeline | 10 MB | 5-15 min | Full analysis |

### Scalability

| Metric | Limit |
|--------|-------|
| Queue size | Unlimited (disk) |
| Concurrent workers | 10+ (limited by Colab policy) |
| Job result size | ~100 MB (file storage) |
| API throughput | 100+ req/sec |

## Monitoring & Metrics

```
Dashboard:
http://localhost:8000/dashboard

Key Metrics:
✓ Total jobs submitted
✓ Active processing jobs
✓ Completed/failed ratio
✓ Average execution time
✓ Worker availability
✓ Queue depth
✓ Result cache size
```

## Error Handling

```
Client Side:
├── Connection errors ──► Reconnect with exponential backoff
├── Timeout on job ──► Try again with longer timeout
└── Failed job ──► Check error message, retry

Server Side:
├── Invalid payload ──► Return 400 + error details
├── Worker crash ──► Requeue job after timeout
└── Storage full ──► Archive old results

Worker Side:
├── GPU memory error ──► Reduce batch size, retry
├── Timeout ──► Task exceeds time limit
└── Connection lost ──► Reconnect to server
```

## Integration Points

### With gitsec-agent

```python
# foundation.ipynb
from gpu_orchestration.client import GPUClient

# Instead of local:
embeddings_local = model.encode(texts)

# Use GPU:
client = GPUClient()
job_id = client.embed_texts(texts)
embeddings = client.get_result(job_id)["embeddings"]
```

### With Existing ML Pipelines

```python
# Replace slow local GPU code
# Before:
model = SentenceTransformer("all-MiniLM-L6-v2")
embeddings = model.encode(1_000_000_texts)  # Super slow

# After:
client = GPUClient()
job_id = client.embed_texts(1_000_000_texts)
embeddings = client.wait_for_result(job_id)
```

## Troubleshooting Matrix

| Problem | Symptom | Solution |
|---------|---------|----------|
| Server down | Cannot connect | Start: `python -m gpu_orchestration.server` |
| Worker not registered | Jobs stuck in queue | Check Colab is running worker |
| ngrok URL expired | Connection refused | Get new ngrok URL and update Colab |
| Out of memory | GPU error in worker | Reduce batch size |
| Very slow | Long wait times | Add more workers (multiple Colabs) |

## Next Steps

1. ✅ Local development works
2. 📈 Deploy FastAPI to AWS/GCP
3. 🔐 Add authentication layer
4. 💾 Migrate to PostgreSQL + S3
5. 📊 Add monitoring dashboard
6. 🚀 Scale workers globally
