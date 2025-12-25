"""
Delta Project Configuration - Production Ready

Configuration for:
- SRA Algorithm (Napoleon Algorithm)
- AI Servers
- Network Monitoring
- GNS3/SDN Integration
- Performance Metrics
"""
import os
from pathlib import Path

# ============================================================================
# Base Paths
# ============================================================================
BASE_DIR = Path(__file__).parent.parent
LOGS_DIR = BASE_DIR / "logs"
TOPOLOGY_DIR = BASE_DIR / "topology_configs"
MODELS_DIR = BASE_DIR / "src" / "models"

# Ensure directories exist
LOGS_DIR.mkdir(exist_ok=True)
MODELS_DIR.mkdir(exist_ok=True)

# Fix for joblib/loky CPU detection on Windows
os.environ["LOKY_MAX_CPU_COUNT"] = "4"

# ============================================================================
# SRA Algorithm Configuration (Napoleon Algorithm)
# Based on sra_extracted.txt equations
# ============================================================================
SRA_CONFIG = {
    # Structured Randomness Coefficient (Equation 1)
    # Cs ∈ [0,1] where 0=deterministic, 1=random
    "cs": 0.45,
    "cs_min": 0.2,
    "cs_max": 0.7,
    "cs_adaptive": True,
    
    # Cs Adaptation Rate (Algorithm 1, line 12)
    # Cs(t+1) = alpha * Cs(t) + (1-alpha) * g(delta_F)
    "cs_adaptation_rate": 0.9,
    
    # Temporal Delay Parameters (Equation 2)
    # D_t = f(t, R) with range [min, max]
    "delay_min_ms": 500,
    "delay_max_ms": 2000,
    
    # Perturbation Factor (Delta doc 4.3: 10%)
    "perturbation_factor": 0.1,
    
    # Stability Parameters (Theorem 5.1)
    "lipschitz_l1": 0.1,
    "lipschitz_l2": 0.001,
}

# ============================================================================
# AI Server Configuration
# ============================================================================
AI_CONFIG = {
    "num_servers": 3,
    "training_window": 100,
    "decision_threshold": 0.65,
    
    "server1": {
        "name": "AI-Server-1",
        "model_type": "autoencoder",
        "latent_dim": 16,
        "epochs": 50,
        "contamination": 0.15,
        "n_estimators": 150,
    },
    "server2": {
        "name": "AI-Server-2",
        "model_type": "deep_autoencoder",
        "latent_dim": 8,
        "epochs": 50,
        "n_neighbors": 25,
        "contamination": 0.15,
    },
    "server3": {
        "name": "AI-Server-3",
        "model_type": "neural_classifier",
        "epochs": 30,
        "std_threshold": 2.5,
    },
}

# ============================================================================
# Network Monitoring Configuration
# ============================================================================
NETWORK_CONFIG = {
    "metrics_interval_sec": 5,
    "history_size": 1000,
    "anomaly_injection_prob": 0.05,
    "metrics": ["latency", "bandwidth", "packet_loss", "connection_count"],
    "normal_ranges": {
        "latency": (10, 50),       # ms
        "bandwidth": (80, 100),    # Mbps
        "packet_loss": (0, 0.5),   # %
        "connection_count": (50, 200),
    },
}

# ============================================================================
# GNS3 Configuration
# ============================================================================
GNS3_CONFIG = {
    "enabled": False,
    "server_url": "http://localhost:3080",
    "project_name": "Delta_Airport_Network",
    "api_version": "v2",
    "timeout": 10,
    "poll_interval": 5,
}

# ============================================================================
# SDN Controller Configuration
# ============================================================================
SDN_CONFIG = {
    "enabled": False,
    "controller_type": "ryu",
    "ryu_url": "http://localhost:8080",
    "openflow_version": "1.3",
    "flow_priority_base": 1000,
    "flow_timeout": 300,
}

# ============================================================================
# Decision Execution Configuration
# ============================================================================
DECISION_CONFIG = {
    "actions": ["normal", "reroute", "block", "throttle", "restore"],
    "max_history": 500,
    "action_cooldown_sec": 10,
}

# ============================================================================
# Server Configuration
# ============================================================================
SERVER_CONFIG = {
    "host": "0.0.0.0",
    "port": 5000,
    "debug": False,  # Production: False
    "monitoring_loop_interval": 5,
    "enable_auto_healing": True,
}

# ============================================================================
# Logging Configuration
# ============================================================================
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "json_format": True,  # Enable structured JSON logging
    "decision_log": str(LOGS_DIR / "decisions.log"),
    "metrics_log": str(LOGS_DIR / "metrics.log"),
    "system_log": str(LOGS_DIR / "system.log"),
    "performance_log": str(LOGS_DIR / "performance.log"),
    "max_bytes": 10 * 1024 * 1024,
    "backup_count": 5,
}

# ============================================================================
# Performance KPIs (Delta doc Phase 5)
# ============================================================================
PERFORMANCE_KPIS = {
    "mean_recovery_time_target": 3.0,   # seconds
    "detection_accuracy_target": 0.90,   # 90%
    "stability_score_target": 0.80,      # 0.8+
    "decision_efficiency_target": 0.85,  # 85%
}

# ============================================================================
# AI Cluster Configuration (Distributed Mode)
# ============================================================================
AI_CLUSTER_CONFIG = {
    "enabled": False,
    "nodes": [
        "http://localhost:5001",
        "http://localhost:5002",
        "http://localhost:5003"
    ],
    "timeout": 2.0,
    "consensus_threshold": 0.66,  # 2/3 majority
}

# ============================================================================
# Decision Constants
# ============================================================================
DECISION_NORMAL = "normal"
DECISION_REROUTE = "reroute"
DECISION_BLOCK = "block"
DECISION_THROTTLE = "throttle"
DECISION_RESTORE = "restore"
