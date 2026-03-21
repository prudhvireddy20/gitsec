"""
Colab GPU Worker Notebook
Runs in Google Colab and processes GPU jobs from orchestration server
Copy this to your Colab workspace and run
"""

# Cell 1: Setup and Install
import subprocess
import sys

print("📦 Installing dependencies...")
packages = [
    "requests",
    "sentence-transformers",
    "scikit-learn",
    "hdbscan",
    "pandas",
    "numpy"
]

for pkg in packages:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", pkg])

print("✅ Dependencies installed")

# Cell 2: Download GPU Worker Code
print("📥 Downloading GPU Worker...")

import requests
import os

# You could fetch from GitHub or use local files
# For now, we'll include the worker code directly

gpu_worker_code = '''
[GPU Worker code will be embedded here]
'''

os.makedirs("/tmp/gpu_worker", exist_ok=True)

# Cell 3: Configuration
SERVER_URL = "http://your-server:8000"  # Change to your server URL
WORKER_ID = "colab-gpu-worker"
GPU_TYPE = "T4"  # or A100, V100, etc based on Colab allocation

print(f"""
🚀 GPU Worker Configuration
══════════════════════════════════════
Server URL: {SERVER_URL}
Worker ID:  {WORKER_ID}
GPU Type:   {GPU_TYPE}
══════════════════════════════════════
""")

# Cell 4: Start Worker
print("🔥 Starting GPU Worker Loop...")
print("Press Ctrl+C to stop\n")

# Import and start worker
from gpu_orchestration.colab.gpu_worker import GPUWorker

worker = GPUWorker(SERVER_URL, WORKER_ID, GPU_TYPE)
worker.run()
