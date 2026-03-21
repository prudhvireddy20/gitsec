# GPU Orchestration: VS Code Quick Start

Get your GPU tasks running in 5 minutes.

## 🚀 Quick Setup

### Step 1: Install and Configure

```bash
# From your gitsec-agent directory
cd gpu_orchestration

# Install dependencies
pip install -r requirements.txt

# (Optional) Create .env for persistence
cat > ../.env << EOF
GPU_SERVER_URL=http://localhost:8000
WORKER_ID=colab-worker-1
GPU_TYPE=T4
EOF
```

### Step 2: Start FastAPI Server

**Terminal 1: Start Server**
```bash
cd /path/to/gitsec-agent/gpu_orchestration
python -m server.main
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

Test it:
```bash
curl http://localhost:8000/health
# Response: {"status": "healthy", "timestamp": "..."}
```

### Step 3: Setup Colab Worker (5 min)

1. Open [Google Colab](https://colab.research.google.com)
2. Create new notebook
3. Paste this into first cell:

```python
# Cell 1: Install dependencies
import subprocess, sys
packages = ["requests", "sentence-transformers", "scikit-learn", "hdbscan", "pandas"]
for pkg in packages:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", pkg])
print("✅ Dependencies installed")
```

4. Run cell 2 to start worker:

```python
# Cell 2: Start GPU Worker
import os
os.environ["GPU_SERVER_URL"] = "http://YOUR_SERVER_URL:8000"  # See Step 4
os.environ["WORKER_ID"] = "colab-gpu-worker-1"
os.environ["GPU_TYPE"] = "T4"  # or A100, v100, etc

# Download and run worker
import subprocess
import sys
subprocess.check_call([
    sys.executable, "-m", "pip", "install", "-q",
    "https://github.com/your-repo/gitsec-agent/archive/main.zip"
])

from gpu_orchestration.colab import GPUWorker
worker = GPUWorker(
    os.environ["GPU_SERVER_URL"],
    os.environ["WORKER_ID"],
    os.environ["GPU_TYPE"]
)
worker.run()  # Runs indefinitely - worker polls for jobs
```

### Step 4: Expose Server to Internet (for Colab)

**Option A: ngrok (Easiest)**
```bash
# Install: https://ngrok.com/
brew install ngrok  # macOS
# or download from https://ngrok.com/download

# In new terminal, expose your server
ngrok http 8000

# Copy the public URL from ngrok output
# e.g., https://xxxx-xx-xxx-xxx-xx.ngrok-free.app
```

Update Colab cell 2:
```python
os.environ["GPU_SERVER_URL"] = "https://xxxx-xx-xxx-xxx-xx.ngrok-free.app"
```

**Option B: SSH Tunnel**
```bash
# If you have SSH access
ssh -R 8000:localhost:8000 user@remote-server.com
```

### Step 5: Submit Jobs from VS Code

**Python Script Example:**
```python
from gpu_orchestration.client import GPUClient

# Initialize
client = GPUClient(server_url="http://localhost:8000")

# Check server is up
client.print_stats()

# Simple embedding job
texts = [
    "vulnerability detection",
    "exploit framework",
    "security scanning"
]

job_id = client.embed_texts(texts, wait=False)
print(f"Job submitted: {job_id}")

# Check status
status = client.get_status(job_id)
print(f"Status: {status.status}")

# Wait for result
result = client.wait_for_result(job_id)
print(f"Embeddings shape: {len(result['result']['embeddings'])}")
```

**Jupyter Notebook:**
```python
# Cell 1: Setup
from gpu_orchestration.client import GPUClient
client = GPUClient()

# Cell 2: Submit
job_id = client.run_foundation_pipeline(
    json_data=repos_data,
    domain="cybersecurity",
    wait=False
)

# Cell 3: Monitor
import time
while True:
    status = client.get_status(job_id)
    print(f"Progress: {status.progress_percent}%")
    if status.status == "completed":
        break
    time.sleep(5)

# Cell 4: Results
result = client.get_result(job_id)
```

## 📊 Dashboard & Monitoring

**Web Dashboard:**
```
http://localhost:8000/dashboard
```

**Command Line:**
```bash
# From project root
python -m gpu_orchestration.client stats
python -m gpu_orchestration.client list
python -m gpu_orchestration.client status JOB_ID_HERE
python -m gpu_orchestration.client result JOB_ID_HERE
python -m gpu_orchestration.client workers
```

## 🧪 Run Examples

```bash
# Embedding example
python gpu_orchestration/examples/example_embeddings.py

# Clustering example
python gpu_orchestration/examples/example_clustering.py
```

## 🛠️ Troubleshooting

### "Cannot connect to server"
```bash
# Check if server is running
curl http://localhost:8000/health

# If not, start it:
python -m gpu_orchestration.server
```

### Worker won't register
```bash
# Check server URL in Colab
print(os.environ.get("GPU_SERVER_URL"))

# Test connectivity from Colab
import requests
try:
    r = requests.get(os.environ["GPU_SERVER_URL"] + "/health")
    print(f"✅ Connected: {r.json()}")
except Exception as e:
    print(f"❌ Cannot connect: {e}")
```

### Jobs stuck in QUEUED
```bash
# Check if workers are registered
python -m gpu_orchestration.client workers

# Check worker is running in Colab
# Look for "Worker started" message
```

### Colab session timeout
- Colab notebooks auto-disconnect after ~12 hours
- Solution: Use Colab Pro for longer sessions, or restart worker periodically
- Worker will reconnect and resume polling

## 💡 Tips

1. **Keep Server Running**: Use `screen`, `tmux`, or cloud server to keep FastAPI always on
2. **Multiple Workers**: Start several Colab notebooks for parallel processing
3. **Large Batches**: Group many embeddings into single job (more efficient)
4. **Monitor Closely**: Check stats before submitting large jobs
5. **Storage**: Results stored locally in `gpu_orchestration/storage/`

## 📚 Common Patterns

### Pattern: Foundation Pipeline on GPU

```python
# Load your collector output
import json
with open("output/github_security_intelligence.json") as f:
    data = json.load(f)

# Submit to GPU (takes 5-10 minutes)
client = GPUClient()
job_id = client.run_foundation_pipeline(
    json_data=data,
    domain="cybersecurity"
)

# Wait for result
result = client.wait_for_result(job_id, timeout=600)

# Save enriched output
with open(f"output/enriched_{result['domain']}.json", "w") as f:
    json.dump(result['result'], f, indent=2)
```

### Pattern: Batch Processing

```python
# Process 1000s of texts efficiently
all_texts = [...]  # List of million descriptions
batch_size = 500

job_ids = []
for i in range(0, len(all_texts), batch_size):
    batch = all_texts[i:i+batch_size]
    job_id = client.embed_texts(batch, wait=False)
    job_ids.append(job_id)

# Collect results
all_embeddings = []
for job_id in job_ids:
    result = client.wait_for_result(job_id)
    all_embeddings.extend(result['result']['embeddings'])
```

### Pattern: Periodic Background Job

```python
import schedule
import time

def run_weekly_analysis():
    print("Running weekly GPU analysis...")
    job_id = client.run_foundation_pipeline(data, "cybersecurity")
    result = client.wait_for_result(job_id, timeout=7200)
    # Process result...

schedule.every().monday.at("02:00").do(run_weekly_analysis)

while True:
    schedule.run_pending()
    time.sleep(60)
```

## 🚀 Next Steps

1. ✅ Server running locally
2. ✅ Worker running on Colab
3. ✅ Submit your first job
4. 📈 Scale to multiple workers
5. 🌐 Deploy server to cloud (AWS, GCP, etc)
6. 📊 Monitor with Prometheus/Grafana
7. 💾 Move queue to PostgreSQL + S3

## 📖 Full Documentation

See [README.md](README.md) for:
- Detailed API reference
- Deployment options
- Configuration guide
- Performance tuning
- Troubleshooting guide
