"""
Example: Clustering Large Dataset on GPU
Demo of distributed clustering workflow
"""

import numpy as np
from gpu_orchestration.client import GPUClient
import time


def main():
    print("=" * 70)
    print("GPU ORCHESTRATION - CLUSTERING EXAMPLE")
    print("=" * 70)
    
    # Connect to server
    print("\n1️⃣  Connecting to GPU server...")
    client = GPUClient(server_url="http://localhost:8000")
    
    # Generate sample feature vectors
    print("\n2️⃣  Generating sample features...")
    n_samples = 100
    n_features = 50
    
    # Create 3 synthetic clusters
    np.random.seed(42)
    cluster1 = np.random.normal(loc=[0]*n_features, scale=0.5, size=(30, n_features))
    cluster2 = np.random.normal(loc=[5]*n_features, scale=0.5, size=(40, n_features))
    cluster3 = np.random.normal(loc=[-5]*n_features, scale=0.5, size=(30, n_features))
    
    features = np.vstack([cluster1, cluster2, cluster3]).tolist()
    print(f"   Generated {len(features)} feature vectors")
    print(f"   Feature dimension: {n_features}")
    
    # Submit clustering job
    print("\n3️⃣  Submitting clustering job (HDBSCAN)...")
    job_id = client.cluster_features(
        features=features,
        method="hdbscan",
        wait=False
    )
    print(f"   Job ID: {job_id}")
    
    # Wait for completion
    print("\n4️⃣  Waiting for clustering to complete...")
    result = client.wait_for_result(job_id, timeout=300)
    
    # Display results
    print("\n5️⃣  Clustering Results:")
    cluster_result = result['result']
    
    labels = cluster_result['labels']
    n_clusters = cluster_result['n_clusters']
    n_noise = cluster_result['n_noise']
    
    print(f"   Clusters found: {n_clusters}")
    print(f"   Noise points: {n_noise}")
    
    # Show cluster distribution
    from collections import Counter
    counts = Counter(labels)
    print(f"\n   Cluster distribution:")
    for cluster_id, count in sorted(counts.items()):
        if cluster_id == -1:
            print(f"      Noise: {count:3d} points")
        else:
            print(f"      Cluster {cluster_id}: {count:3d} points")
    
    print(f"\n   Execution time: {result['execution_time_seconds']:.2f}s")
    print(f"   Result size: {result['result_size_mb']:.2f} MB")
    
    # Try KMeans as well
    print("\n6️⃣  Comparing with KMeans clustering...")
    job_id2 = client.cluster_features(
        features=features,
        method="kmeans",
        n_clusters=3,
        wait=False
    )
    
    result2 = client.wait_for_result(job_id2, timeout=300)
    cluster_result2 = result2['result']
    
    print(f"   KMeans with k=3:")
    labels2 = cluster_result2['labels']
    counts2 = Counter(labels2)
    for cluster_id, count in sorted(counts2.items()):
        print(f"      Cluster {cluster_id}: {count:3d} points")
    
    print("\n" + "=" * 70)
    print("✅ Clustering example complete!")
    print("=" * 70)


if __name__ == "__main__":
    main()
