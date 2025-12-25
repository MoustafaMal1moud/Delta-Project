"""
Benchmark for SRA Core Decision Making
"""

import time
import pytest
import sys
import os
import statistics

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src'))

from sra_core import StructuredRandomnessAlgorithm

def benchmark_sra_decision_latency():
    sra = StructuredRandomnessAlgorithm()
    
    # Setup dummy inputs
    ai_decisions = [
        {"decision": "block", "metadata": {"score": 0.8}},
        {"decision": "throttle", "metadata": {"score": 0.6}},
        {"decision": "normal", "metadata": {"score": 0.9}}
    ]
    entropy = 0.5
    
    # Warmup
    for _ in range(100):
        sra.make_decision(ai_decisions, entropy)
        
    # Benchmark
    latencies = []
    iterations = 1000
    
    print(f"\nBenchmarking SRA Decision ({iterations} iterations)...")
    
    start_total = time.perf_counter()
    for _ in range(iterations):
        t0 = time.perf_counter()
        sra.make_decision(ai_decisions, entropy)
        t1 = time.perf_counter()
        latencies.append((t1 - t0) * 1000) # ms
    end_total = time.perf_counter()
    
    avg_latency = statistics.mean(latencies)
    p95 = statistics.quantiles(latencies, n=20)[18]  # 95th percentile ~ index 18/20
    max_latency = max(latencies)
    
    print(f"SRA Mean Latency: {avg_latency:.4f} ms")
    print(f"SRA P95 Latency:  {p95:.4f} ms")
    print(f"SRA Max Latency:  {max_latency:.4f} ms")
    print(f"Total Time:       {end_total - start_total:.4f} s")
    
    # Assertions for performance budget (e.g., < 10ms per decision)
    assert avg_latency < 5.0, "SRA mean latency exceeded 5ms budget"
    assert p95 < 10.0, "SRA P95 latency exceeded 10ms budget"

if __name__ == "__main__":
    benchmark_sra_decision_latency()
