"""
Example: Quick Start with Embeddings
Run this to test GPU orchestration end-to-end
"""

def main():
    from gpu_orchestration.client import GPUClient
    import time
    
    print("=" * 70)
    print("GPU ORCHESTRATION - EMBEDDING EXAMPLE")
    print("=" * 70)
    
    # Connect to server
    print("\n1️⃣  Connecting to GPU server...")
    try:
        client = GPUClient(server_url="http://localhost:8000")
    except Exception as e:
        print(f"❌ Cannot connect to server at http://localhost:8000")
        print(f"   Error: {e}")
        print(f"\n   Start server with:")
        print(f"   >>> python -m gpu_orchestration.server")
        return
    
    # Submit embedding job
    print("\n2️⃣  Submitting embedding job...")
    texts = [
        "Cybersecurity vulnerabilities in open source",
        "Machine learning model compression techniques",
        "Distributed system architecture patterns",
        "Cloud-native application development",
        "Container orchestration with Kubernetes"
    ]
    
    job_id = client.embed_texts(texts, model="all-MiniLM-L6-v2", wait=False)
    print(f"   Job ID: {job_id}")
    print(f"   Texts to embed: {len(texts)}")
    
    # Check status while waiting
    print("\n3️⃣  Waiting for results...")
    max_wait = 60
    start = time.time()
    
    while time.time() - start < max_wait:
        status = client.get_status(job_id)
        print(f"   Status: {status.status.upper():12s} | Progress: {status.progress_percent:3d}% | {status.message}")
        
        if status.status == "completed":
            break
        elif status.status == "failed":
            print(f"❌ Job failed!")
            result = client.get_result(job_id)
            print(f"   Error: {result.get('error')}")
            return
        
        time.sleep(2)
    else:
        print(f"⏱️  Timeout after {max_wait}s")
        return
    
    # Get result
    print("\n4️⃣  Retrieving results...")
    result = client.get_result(job_id)
    
    embeddings = result['result']['embeddings']
    print(f"   ✅ Got {len(embeddings)} embeddings")
    print(f"   Embedding dimension: {len(embeddings[0])}")
    print(f"   Execution time: {result['execution_time_seconds']:.2f}s")
    
    # Show first embedding
    print("\n5️⃣  Sample embedding (first 10 dimensions):")
    first_emb = embeddings[0][:10]
    print(f"   {[f'{x:.4f}' for x in first_emb]}")
    
    # Show server stats
    print("\n6️⃣  Server Statistics:")
    client.print_stats()
    
    print("=" * 70)
    print("✅ Example complete! Try other endpoints:")
    print("   • client.cluster_features() for clustering")
    print("   • client.listing_jobs() to see all jobs")
    print("   • client.get_workers() to see connected workers")
    print("=" * 70)


if __name__ == "__main__":
    main()
