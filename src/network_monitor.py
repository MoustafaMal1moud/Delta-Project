"""
Network Metrics Monitoring System

Supports both simulated metrics and real metrics from GNS3 network
"""

import random
import time
from typing import Dict, List
from collections import deque
from datetime import datetime
import numpy as np

from config import NETWORK_CONFIG, GNS3_CONFIG
from logger import delta_logger


class NetworkMetricsSimulator:
    """
    Simulates realistic network metrics for testing
    
    Generates normal traffic patterns and can inject anomalies
    """
    
    def __init__(self):
        self.config = NETWORK_CONFIG
        self.anomaly_active = False
        self.anomaly_type = None
        delta_logger.info("Network metrics simulator initialized")
    
    def generate_metrics(self) -> Dict:
        """
        Generate a snapshot of network metrics
        
        Returns:
            Dictionary with keys: latency, bandwidth, packet_loss, connection_count, timestamp
        """
        if self.anomaly_active:
            metrics = self._generate_anomaly_metrics()
        else:
            metrics = self._generate_normal_metrics()
            
            # Random chance to inject an anomaly
            if random.random() < self.config["anomaly_injection_prob"]:
                self.inject_anomaly()
        
        metrics["timestamp"] = datetime.now().isoformat()
        return metrics
    
    def _generate_normal_metrics(self) -> Dict:
        """Generate metrics within normal ranges"""
        metrics = {}
        
        for metric_name in self.config["metrics"]:
            min_val, max_val = self.config["normal_ranges"][metric_name]
            
            # Generate value with some natural variation
            mid = (min_val + max_val) / 2
            std = (max_val - min_val) / 6  # Most values within range
            
            value = random.gauss(mid, std)
            value = max(min_val * 0.8, min(max_val * 1.2, value))  # Soft clamping
            
            metrics[metric_name] = round(value, 2)
        
        return metrics
    
    def _generate_anomaly_metrics(self) -> Dict:
        """Generate anomalous metrics based on anomaly type"""
        metrics = self._generate_normal_metrics()
        
        if self.anomaly_type == "link_failure":
            # Simulate link failure: high latency, low bandwidth, high packet loss
            metrics["latency"] = random.uniform(200, 500)
            metrics["bandwidth"] = random.uniform(5, 20)
            metrics["packet_loss"] = random.uniform(10, 30)
        
        elif self.anomaly_type == "ddos_attack":
            # Simulate DDoS: very high connections, high latency, packet loss
            metrics["connection_count"] = random.uniform(500, 1000)
            metrics["latency"] = random.uniform(150, 300)
            metrics["packet_loss"] = random.uniform(5, 15)
            metrics["bandwidth"] = random.uniform(10, 40)
        
        elif self.anomaly_type == "congestion":
            # Simulate congestion: high latency, reduced bandwidth
            metrics["latency"] = random.uniform(100, 200)
            metrics["bandwidth"] = random.uniform(20, 40)
            metrics["packet_loss"] = random.uniform(2, 8)
            metrics["connection_count"] = random.uniform(250, 400)
        
        return metrics
    
    def inject_anomaly(self, anomaly_type=None):
        """
        Inject a specific type of anomaly
        
        Args:
            anomaly_type: 'link_failure', 'ddos_attack', 'congestion', or None for random
        """
        if anomaly_type is None:
            anomaly_type = random.choice(["link_failure", "ddos_attack", "congestion"])
        
        self.anomaly_active = True
        self.anomaly_type = anomaly_type
        delta_logger.warning(f"Anomaly injected: {anomaly_type}")
    
    def clear_anomaly(self):
        """Clear the active anomaly"""
        if self.anomaly_active:
            delta_logger.info(f"Anomaly cleared: {self.anomaly_type}")
            self.anomaly_active = False
            self.anomaly_type = None


class MetricsCollector:
    """
    Unified metrics collector
    
    Collects from either simulator or real GNS3 network
    """
    
    def __init__(self, use_gns3=False):
        self.use_gns3 = use_gns3 and GNS3_CONFIG["enabled"]
        
        if self.use_gns3:
            from gns3_metrics import GNS3MetricsCollector
            self.collector = GNS3MetricsCollector()
            delta_logger.info("Using GNS3 metrics collector")
        else:
            self.collector = NetworkMetricsSimulator()
            delta_logger.info("Using simulated metrics collector")
        
        self.history = deque(maxlen=NETWORK_CONFIG["history_size"])
        self.latest_metrics = None
    
    def collect_metrics(self) -> Dict:
        """
        Collect current network metrics
        
        Returns:
            Dictionary of current metrics
        """
        metrics = self.collector.generate_metrics() if hasattr(self.collector, 'generate_metrics') \
                  else self.collector.collect_metrics()
        
        self.latest_metrics = metrics
        self.history.append(metrics)
        
        # Log metrics
        delta_logger.log_metrics("network", metrics)
        
        return metrics
    
    def get_history(self, count=None) -> List[Dict]:
        """Get historical metrics"""
        if count is None:
            return list(self.history)
        return list(self.history)[-count:]
    
    def get_latest(self) -> Dict:
        """Get the most recent metrics"""
        return self.latest_metrics or self.collect_metrics()
    
    def inject_anomaly(self, anomaly_type=None):
        """Inject an anomaly (only works with simulator)"""
        if hasattr(self.collector, 'inject_anomaly'):
            self.collector.inject_anomaly(anomaly_type)
        else:
            delta_logger.warning("Cannot inject anomaly: not using simulator")
    
    def clear_anomaly(self):
        """Clear anomaly (only works with simulator)"""
        if hasattr(self.collector, 'clear_anomaly'):
            self.collector.clear_anomaly()
    
    def get_statistics(self) -> Dict:
        """Calculate statistics from historical data"""
        if not self.history:
            return {}
        
        stats = {}
        metric_names = NETWORK_CONFIG["metrics"]
        
        for metric in metric_names:
            values = [h[metric] for h in self.history if metric in h]
            if values:
                stats[metric] = {
                    "mean": np.mean(values),
                    "std": np.std(values),
                    "min": np.min(values),
                    "max": np.max(values),
                    "current": values[-1]
                }
        
        return stats
