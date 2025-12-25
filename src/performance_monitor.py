"""
Performance Monitoring Module - Production Ready

Provides hooks for tracking system performance metrics.
Integrates with SRA performance KPIs (Delta doc Phase 5).
"""

import time
import statistics
from collections import deque
from threading import Lock
from typing import Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime

from logger import delta_logger
from config import PERFORMANCE_KPIS


@dataclass
class PerformanceMetrics:
    """Container for performance metrics data"""
    decision_latency: deque = field(default_factory=lambda: deque(maxlen=1000))
    ai_inference_time: deque = field(default_factory=lambda: deque(maxlen=1000))
    sra_processing_time: deque = field(default_factory=lambda: deque(maxlen=1000))
    executor_time: deque = field(default_factory=lambda: deque(maxlen=1000))
    recovery_times: deque = field(default_factory=lambda: deque(maxlen=1000))


class PerformanceMonitor:
    """
    Track and report performance metrics for Delta Project
    
    Tracks:
    - Decision latency (end-to-end)
    - AI inference time
    - SRA processing time
    - Action execution time
    - Recovery time (anomaly detection to resolution)
    
    KPI Targets (from Delta doc):
    - Mean Recovery Time: < 3.0s
    - Detection Accuracy: > 90%
    - Stability Score: >= 0.8
    """
    
    def __init__(self, max_samples: int = 1000):
        self.max_samples = max_samples
        self.metrics = {
            'decision_latency': deque(maxlen=max_samples),
            'ai_inference_time': deque(maxlen=max_samples),
            'sra_processing_time': deque(maxlen=max_samples),
            'executor_time': deque(maxlen=max_samples),
            'recovery_time': deque(maxlen=max_samples),
        }
        self.lock = Lock()
        
        # Counters for accuracy tracking
        self.total_decisions = 0
        self.correct_decisions = 0
        self.anomalies_detected = 0
        self.recoveries_completed = 0
        
        # Anomaly tracking
        self.anomaly_start_time: Optional[float] = None
    
    def record_latency(self, metric_name: str, latency_ms: float):
        """Record a latency measurement"""
        with self.lock:
            if metric_name in self.metrics:
                self.metrics[metric_name].append(latency_ms)
    
    def record_decision(self, is_correct: bool = True):
        """Record a decision for accuracy tracking"""
        with self.lock:
            self.total_decisions += 1
            if is_correct:
                self.correct_decisions += 1
    
    def record_anomaly_detected(self):
        """Mark start of an anomaly"""
        with self.lock:
            if self.anomaly_start_time is None:
                self.anomaly_start_time = time.time()
                self.anomalies_detected += 1
    
    def record_recovery_completed(self):
        """Mark completion of recovery, calculate recovery time"""
        with self.lock:
            if self.anomaly_start_time is not None:
                recovery_time = time.time() - self.anomaly_start_time
                self.metrics['recovery_time'].append(recovery_time * 1000)  # ms
                self.recoveries_completed += 1
                self.anomaly_start_time = None
                return recovery_time
            return None
    
    def get_stats(self, metric_name: str) -> Dict:
        """Get statistics for a specific metric"""
        with self.lock:
            if metric_name not in self.metrics or not self.metrics[metric_name]:
                return {}
            
            data = list(self.metrics[metric_name])
            return {
                'count': len(data),
                'mean': statistics.mean(data),
                'median': statistics.median(data),
                'min': min(data),
                'max': max(data),
                'stdev': statistics.stdev(data) if len(data) > 1 else 0,
                'p95': self._percentile(data, 95),
                'p99': self._percentile(data, 99),
            }
    
    def _percentile(self, data: List[float], percentile: int) -> float:
        """Calculate percentile value"""
        if not data:
            return 0.0
        sorted_data = sorted(data)
        index = int(len(sorted_data) * percentile / 100)
        return sorted_data[min(index, len(sorted_data) - 1)]
    
    def get_all_stats(self) -> Dict:
        """Get statistics for all metrics"""
        return {
            name: self.get_stats(name)
            for name in self.metrics.keys()
        }
    
    def get_kpis(self) -> Dict:
        """Get KPI status against targets"""
        with self.lock:
            # Calculate KPIs
            recovery_data = list(self.metrics['recovery_time'])
            mean_recovery_time = statistics.mean(recovery_data) / 1000 if recovery_data else 0.0
            
            detection_accuracy = (
                self.correct_decisions / max(1, self.total_decisions)
            )
            
            return {
                'mean_recovery_time': {
                    'value': mean_recovery_time,
                    'target': PERFORMANCE_KPIS['mean_recovery_time_target'],
                    'status': 'OK' if mean_recovery_time < PERFORMANCE_KPIS['mean_recovery_time_target'] else 'FAIL'
                },
                'detection_accuracy': {
                    'value': detection_accuracy,
                    'target': PERFORMANCE_KPIS['detection_accuracy_target'],
                    'status': 'OK' if detection_accuracy > PERFORMANCE_KPIS['detection_accuracy_target'] else 'FAIL'
                },
                'counters': {
                    'total_decisions': self.total_decisions,
                    'correct_decisions': self.correct_decisions,
                    'anomalies_detected': self.anomalies_detected,
                    'recoveries_completed': self.recoveries_completed
                }
            }
    
    def print_report(self):
        """Print performance report to logs"""
        delta_logger.info("=" * 50)
        delta_logger.info("Performance Report:")
        delta_logger.info("=" * 50)
        
        for metric_name, stats in self.get_all_stats().items():
            if stats:
                delta_logger.info(
                    f"  {metric_name}: "
                    f"avg={stats['mean']:.2f}ms, "
                    f"p95={stats['p95']:.2f}ms, "
                    f"p99={stats['p99']:.2f}ms "
                    f"(n={stats['count']})"
                )
        
        kpis = self.get_kpis()
        delta_logger.info("-" * 50)
        delta_logger.info("KPIs:")
        for kpi_name, kpi_data in kpis.items():
            if isinstance(kpi_data, dict) and 'value' in kpi_data:
                delta_logger.info(
                    f"  {kpi_name}: {kpi_data['value']:.3f} "
                    f"(target: {kpi_data['target']}) [{kpi_data['status']}]"
                )


class TimingContext:
    """Context manager for timing code blocks"""
    
    def __init__(self, monitor: PerformanceMonitor, metric_name: str):
        self.monitor = monitor
        self.metric_name = metric_name
        self.start_time: Optional[float] = None
    
    def __enter__(self):
        self.start_time = time.time()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.start_time:
            elapsed_ms = (time.time() - self.start_time) * 1000
            self.monitor.record_latency(self.metric_name, elapsed_ms)


# Global performance monitor instance
perf_monitor = PerformanceMonitor()
