# GETTING STARTED: GPU Orchestration for gitsec-agent

Complete walkthrough to get your first GPU job running in 10 minutes.

## ⏱️ Quick Timeline

- **3 min**: Terminal setup (start server)
- **5 min**: Colab setup (start worker)  
- **2 min**: Submit job from VS Code
- ✅ **Done**: Monitor results in real-time

## 🔧 Prerequisites

✅ Python 3.8+ installed
✅ pip package manager
✅ Google Colab account (free)
✅ 5 min of free time

## Step 1: Install Package Dependencies (2 min)

```bash
# Navigate to gitsec-agent
cd /path/to/gitsec-agent

# Install GPU orchestration
pip install -r gpu_orchestration/requirements.txt

# Verify installation
python -c "from gpu_orchestration.client import GPUClient; print('✅ Ready')"
```

## Step 2: Start FastAPI Server Locally (1 min)

**Terminal 1:**
```bash
cd /path/to/gitsec-agent

# Start server (runs in foreground)
python -m gpu_orchestration.server.main

# Expected output:
# INFO:     Uvicorn running on http://0.0.0.0:8000
# INFO:     Application startup complete
```

**Verify it works:**
```bash
# In another terminal
curl http://localhost:8000/health
# Response: {"status":"healthy","timestamp":"..."}
```

## Step 3: Expose Server to Internet with ngrok (2 min)

Your Colab worker needs to reach your local server. Use ngrok:

**Terminal 2:**
```bash
# Install ngrok (macOS)
brew install ngrok

# Or download: https://ngrok.com/download

# Expose port 8000
ngrok http 8000

# You'll see output like:
# Forwarding   https://xxxx-xx-xxx-xxx-xx.ngrok-free.app -> http://localhost:8000
# 
# Copy that URL (it's your public server address)
```

## Step 4: Start Colab GPU Worker (3 min)

1. Open new tab → https://colab.research.google.com
2. Create new notebook
3. Copy this into **Cell 1** and run:

```python
# Cell 1: Install dependencies
import subprocess
import sys

packages = ["requests", "sentence-transformers", "scikit-learn", "hdbscan", "pandas"]

for pkg in packages:
    print(f"Installing {pkg}...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", pkg])

print("✅ Dependencies installed!")
```

4. Copy this into **Cell 2** and run:

```python
# Cell 2: Download and start worker

# Set your ngrok URL here (from step 3)
SERVER_URL = "https://xxxx-xx-xxx-xxx-xx.ngrok-free.app"  # ← UPDATE THIS

import os
os.environ["GPU_SERVER_URL"] = SERVER_URL
os.environ["WORKER_ID"] = "colab-gpu-worker"
os.environ["GPU_TYPE"] = "T4"

# Install gpu orchestration package
import subprocess
subprocess.check_call([
    "pip", "install", "-q",
    "git+https://github.com/YOUR_REPO/gitsec-agent.git#egg=gpu_orchestration&subdirectory=gpu_orchestration"
])

# Start worker (will run indefinitely, polling for jobs)
from gpu_orchestration.colab.gpu_worker import GPUWorker

worker = GPUWorker(SERVER_URL, "colab-gpu-worker", "T4")
print("🚀 Worker started! Processing jobs...")
worker.run()
```

Expected Colab output:
```
✅ Worker registered: colab-gpu-worker (T4)
🚀 Worker started. Polling at https://xxxx...
   Worker ID: colab-gpu-worker
   GPU Type: T4
  No jobs available, sleeping 5s...
  No jobs available, sleeping 5s...
```

## Step 5: Submit Your First GPU Job (1 min)

**VS Code / Local Terminal:**

Create file `test_gpu_job.py`:
```python
from gpu_orchestration.client import GPUClient

print("Connecting to GPU server...")
client = GPUClient(server_url="http://localhost:8000")

print("\nServer status:")
client.print_stats()

print("\n" + "="*60)
print("Submitting embedding job...")
print("="*60)

texts = [
    "cybersecurity vulnerability detection",
    "machine learning model optimization",
    "javascript framework ecosystem",
    "kubernetes container orchestration"
]

job_id = client.embed_texts(texts, wait=False)
print(f"\n✅ Job submitted!")
print(f"   Job ID: {job_id}")
print(f"   Texts: {len(texts)}")

print(f"\nWaiting for GPU worker to pick up job...")
print("(Check Colab for activity)\n")

# Wait for completion
result = client.wait_for_result(job_id, timeout=120)

print("\n" + "="*60)
print("✅ RESULTS")
print("="*60)
print(f"Embeddings: {len(result['result']['embeddings'])}")
print(f"Dimension: {len(result['result']['embeddings'][0])}")
print(f"Execution time: {result['execution_time_seconds']:.2f}s")

# Show a sample
print(f"\nFirst embedding (first 10 dims):")
first_emb = result['result']['embeddings'][0][:10]
print(f"{[f'{x:.4f}' for x in first_emb]}")
```

**Run it:**
```bash
python test_gpu_job.py
```

Watch Colab output:
```
📦 Processing job xxxxx (type: embedding)
⏳ Embedding 4 texts...
✅ Job xxxxx completed in 2.34s
```

🎉 **Your first GPU job completed!**

## Step 6: Monitor Dashboard (Optional)

Open in browser:
```
http://localhost:8000/dashboard
```

See:
- ✅ Jobs submitted/completed
- ✅ Execution times
- ✅ Worker status
- ✅ Queue statistics

## 📚 What's Next?

### Option A: Run More Examples

```bash
# Clustering example
python gpu_orchestration/examples/example_clustering.py

# Embedding example  
python gpu_orchestration/examples/example_embeddings.py
```

### Option B: Integrate into Foundation Pipeline

```python
# In foundation.ipynb
from gpu_orchestration.client import GPUClient

client = GPUClient()

# Instead of:
embeddings = model.encode(descriptions)

# Do this:
job_id = client.embed_texts(descriptions)
result = client.wait_for_result(job_id)
embeddings = result['result']['embeddings']
```

### Option C: Scale with Multiple Workers

Open multiple Colab notebooks running the worker. Jobs distribute automatically!

## ⚠️ Common Issues & Quick Fixes

### "Cannot connect to server"
```bash
# Make sure server is running
curl http://localhost:8000/health

# If not, start it:
python -m gpu_orchestration.server.main
```

### Colab won't connect
```python
# Verify ngrok URL in Colab
print(os.environ["GPU_SERVER_URL"])

# Test from Colab cell:
import requests
r = requests.get(os.environ["GPU_SERVER_URL"] + "/health")
print(f"✅ Connected: {r.json()}")
```

### Jobs stuck in QUEUED
```bash
# Check if worker is running in Colab
python -m gpu_orchestration.client workers

# Output should show your worker registered
# If not, restart Colab cell 2
```

### ngrok URL expires
- ngrok URLs expire after 2 hours of inactivity
- Get new URL: Restart ngrok, update Colab URL

## 🚀 Production Setup Tips

1. **Keep Server Running**: Use `screen` or `tmux`
   ```bash
   screen -S gpu-server python -m gpu_orchestration.server.main
   # Detach: Ctrl+A then D
   ```

2. **Multiple Workers**: Run several Colab notebooks
   - Each registers as separate worker
   - Jobs distribute automatically

3. **Cloud Deployment**: 
   - Deploy FastAPI to AWS/GCP/Heroku
   - Remove ngrok step (server already public)

4. **Background Jobs**: Use job IDs to launch-and-forget
   ```python
   # Submit
   job_id = client.embed_texts(data, wait=False)
   
   # Later, check status
   status = client.get_status(job_id)
   
   # When ready, retrieve
   result = client.get_result(job_id)
   ```

## 📖 Full Documentation

- [QUICKSTART_VSCODE.md](QUICKSTART_VSCODE.md) - VS Code integration guide
- [ARCHITECTURE.md](ARCHITECTURE.md) - System design deep dive
- [README.md](README.md) - Complete API reference
- [gpu_orchestration/examples/](examples/) - Code examples

## ✅ Checklist

Use this to verify everything works:

- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Server running locally (`python -m gpu_orchestration.server.main`)
- [ ] ngrok exposing server (`ngrok http 8000`)
- [ ] Colab worker running (Cell 2 executed)
- [ ] Worker appears in `python -m gpu_orchestration.client workers`
- [ ] First job submitted successfully
- [ ] Job appears in Colab logs
- [ ] Result retrieved via client
- [ ] Dashboard shows job completion

## 🎯 Success Criteria

You're ready to use GPU orchestration when:

✅ Can submit job from VS Code
✅ Colab worker picks it up in 5 seconds
✅ Results return in < 1 minute
✅ Can see job in dashboard
✅ No error messages

## 🆘 Need Help?

Check [TROUBLESHOOTING.md](TROUBLESHOOTING.md) or the docs folder for:
- Common errors and solutions
- Performance optimization
- Deployment guide
- Advanced configurations

---

**Congratulations! You now have GPU-accelerated task processing! 🚀**

Next: Run `python gpu_orchestration/examples/example_embeddings.py` to test more features.
