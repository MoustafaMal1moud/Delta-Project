"""
Delta Project Logging - Production Ready

Structured JSON logging with:
- System events
- Decision tracking
- Metrics recording
- Performance monitoring
"""

import json
import logging
import logging.handlers
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path

from config import LOGGING_CONFIG, LOGS_DIR


class JSONFormatter(logging.Formatter):
    """Format log records as JSON"""
    
    def format(self, record: logging.LogRecord) -> str:
        log_entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        
        # Add extra fields if present
        if hasattr(record, "extra_data"):
            log_entry["data"] = record.extra_data
        
        # Add exception info
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)
        
        return json.dumps(log_entry)


class DeltaLogger:
    """
    Centralized logging for Delta Project
    
    Provides structured logging for:
    - System events (info, warning, error)
    - AI decisions with SRA metadata
    - Network metrics
    - Performance KPIs
    """
    
    def __init__(self):
        self._setup_loggers()
    
    def _setup_loggers(self):
        """Initialize all loggers"""
        # Main system logger
        self.system = self._create_logger(
            "delta.system",
            LOGGING_CONFIG["system_log"],
            level=LOGGING_CONFIG["level"]
        )
        
        # Decision logger
        self.decisions = self._create_logger(
            "delta.decisions",
            LOGGING_CONFIG["decision_log"],
            json_format=True
        )
        
        # Metrics logger
        self.metrics = self._create_logger(
            "delta.metrics",
            LOGGING_CONFIG["metrics_log"],
            json_format=True
        )
        
        # Performance logger
        self.performance = self._create_logger(
            "delta.performance",
            LOGGING_CONFIG.get("performance_log", str(LOGS_DIR / "performance.log")),
            json_format=True
        )
    
    def _create_logger(
        self,
        name: str,
        filepath: str,
        level: str = "INFO",
        json_format: bool = False
    ) -> logging.Logger:
        """Create a configured logger"""
        logger = logging.getLogger(name)
        logger.setLevel(getattr(logging, level.upper()))
        logger.handlers = []  # Clear existing handlers
        
        # File handler with rotation
        file_handler = logging.handlers.RotatingFileHandler(
            filepath,
            maxBytes=LOGGING_CONFIG["max_bytes"],
            backupCount=LOGGING_CONFIG["backup_count"]
        )
        
        # Console handler
        console_handler = logging.StreamHandler()
        
        # Formatter
        if json_format:
            formatter = JSONFormatter()
        else:
            formatter = logging.Formatter(LOGGING_CONFIG["format"])
        
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
        
        return logger
    
    # ========================================================================
    # System Logging Methods
    # ========================================================================
    
    def info(self, msg: str, **kwargs):
        """Log info message"""
        self.system.info(msg, **kwargs)
    
    def warning(self, msg: str, **kwargs):
        """Log warning message"""
        self.system.warning(msg, **kwargs)
    
    def error(self, msg: str, exc_info: bool = False, **kwargs):
        """Log error message"""
        self.system.error(msg, exc_info=exc_info, **kwargs)
    
    def debug(self, msg: str, **kwargs):
        """Log debug message"""
        self.system.debug(msg, **kwargs)
    
    # ========================================================================
    # Decision Logging
    # ========================================================================
    
    def log_decision(
        self,
        ai_decisions: List[str],
        sra_weights: List[float],
        final_decision: str,
        entropy: float,
        delay_ms: int,
        cs: float = None,
        energy: float = None,
        stability_bound: float = None,
        **extra
    ):
        """Log an SRA decision with full metadata"""
        record = {
            "timestamp": datetime.utcnow().isoformat(),
            "type": "decision",
            "ai_decisions": ai_decisions,
            "sra_weights": sra_weights,
            "final_decision": final_decision,
            "entropy": entropy,
            "delay_ms": delay_ms,
        }
        
        if cs is not None:
            record["cs"] = cs
        if energy is not None:
            record["energy"] = energy
        if stability_bound is not None:
            record["stability_bound"] = stability_bound
        
        record.update(extra)
        
        self.decisions.info(json.dumps(record))
    
    def log_action(
        self,
        action: str,
        target: str,
        result: Dict,
        **extra
    ):
        """Log an executed action"""
        record = {
            "timestamp": datetime.utcnow().isoformat(),
            "type": "action",
            "action": action,
            "target": target,
            "result": result,
        }
        record.update(extra)
        
        self.decisions.info(json.dumps(record))
    
    # ========================================================================
    # Metrics Logging
    # ========================================================================
    
    def log_metrics(
        self,
        metric_type: str,
        data: Dict,
        **extra
    ):
        """Log network metrics"""
        record = {
            "timestamp": datetime.utcnow().isoformat(),
            "type": "metric",
            "metric_type": metric_type,
            "data": data,
        }
        record.update(extra)
        
        self.metrics.info(json.dumps(record))
    
    # ========================================================================
    # Performance Logging
    # ========================================================================
    
    def log_performance(
        self,
        mean_recovery_time: float,
        detection_accuracy: float,
        stability_score: float,
        total_decisions: int,
        anomalies_detected: int,
        recoveries_completed: int,
        kpi_status: Dict[str, bool],
        **extra
    ):
        """Log performance KPIs"""
        record = {
            "timestamp": datetime.utcnow().isoformat(),
            "type": "performance",
            "kpis": {
                "mean_recovery_time": mean_recovery_time,
                "detection_accuracy": detection_accuracy,
                "stability_score": stability_score,
            },
            "counters": {
                "total_decisions": total_decisions,
                "anomalies_detected": anomalies_detected,
                "recoveries_completed": recoveries_completed,
            },
            "status": kpi_status,
        }
        record.update(extra)
        
        self.performance.info(json.dumps(record))


# Global logger instance
delta_logger = DeltaLogger()
