"""
Benchmark for AI Server Inference
"""

import time
import pytest
import sys
import os
import numpy as np
import statistics
import torch

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src'))

from ai_server import AIServer1, AIServer3

def benchmark_ai_inference():
    # Setup
    input_dim = 64
    batch_size = 1
    
    # Check device
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"\nBenchmarking AI Inference on {device}...")
    
    # Init Models
    server1 = AIServer1(input_dim)
    server3 = AIServer3(input_dim, num_classes=2)
    
    # Mock training state so prediction runs logic
    server1.is_trained = True
    server1.threshold = 0.5
    server3.is_trained = True
    
    # Inputs
    features = np.random.randn(batch_size, input_dim).astype(np.float32)
    
    # Warmup
    for _ in range(10):
        server1.predict(features)
        server3.predict(features)
        
    iterations = 500
    latencies_s1 = []
    latencies_s3 = []
    
    print(f"Running {iterations} iterations...")
    
    # Server 1 Benchmark (Autoencoder)
    for _ in range(iterations):
        t0 = time.perf_counter()
        server1.predict(features)
        t1 = time.perf_counter()
        latencies_s1.append((t1 - t0) * 1000)
        
    # Server 3 Benchmark (Classifier)
    for _ in range(iterations):
        t0 = time.perf_counter()
        server3.predict(features)
        t1 = time.perf_counter()
        latencies_s3.append((t1 - t0) * 1000)
        
    # Results
    print(f"--- AI Server 1 (Autoencoder) ---")
    print(f"Mean: {statistics.mean(latencies_s1):.4f} ms")
    print(f"P95:  {statistics.quantiles(latencies_s1, n=20)[18]:.4f} ms")
    
    print(f"--- AI Server 3 (Classifier) ---")
    print(f"Mean: {statistics.mean(latencies_s3):.4f} ms")
    print(f"P95:  {statistics.quantiles(latencies_s3, n=20)[18]:.4f} ms")
    
    # Performance Budget
    assert statistics.mean(latencies_s1) < 20.0, "AI Server 1 too slow"
    assert statistics.mean(latencies_s3) < 20.0, "AI Server 3 too slow"

if __name__ == "__main__":
    benchmark_ai_inference()
