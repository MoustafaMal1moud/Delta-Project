"""
Integration tests for Delta Project
"""

import pytest
import sys
import os
import time
import threading

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from main_server import DeltaMainServer, app
from config import SERVER_CONFIG

class TestIntegration:
    
    @pytest.fixture
    def server(self):
        # Use testing config
        SERVER_CONFIG["monitoring_loop_interval"] = 0.1
        # Initialize the global server instance for the app
        import main_server
        main_server.delta_server = DeltaMainServer()
        return main_server.delta_server
    
    def test_full_workflow(self, server):
        """Test the complete monitoring -> AI -> SRA -> Decision loop"""
        
        # 1. Train AI
        print("Training AI...")
        server.train_ai_servers(training_window=30)
        assert all(ai.is_trained for ai in server.ai_servers)
        
        # 2. Simulate Anomaly
        print("Simulating anomaly...")
        server.metrics_collector.inject_anomaly("link_failure")
        
        # 3. Run one iteration of monitoring loop
        metrics = server.metrics_collector.collect_metrics()
        assert metrics["packet_loss"] > 1.0 or metrics["latency"] > 100
        
        # 4. Get AI proposals
        ai_decisions = [ai.propose_decision(metrics) for ai in server.ai_servers]
        decisions = [d["decision"] for d in ai_decisions]
        assert "reroute" in decisions or "block" in decisions or "throttle" in decisions
        
        # 5. Make SRA decision
        entropy = server.sra.calculate_entropy(metrics)
        final_decision, metadata = server.sra.make_decision(ai_decisions, entropy)
        
        assert final_decision in ["reroute", "block", "throttle", "normal"]
        assert "cs" in metadata
        
        # 6. Execute decision
        result = server.decision_executor.execute(final_decision, metadata)
        assert result["success"] is True
        assert result["action"] == final_decision
    
    def test_api_endpoints(self, server):
        """Test Flask API endpoints"""
        # app is imported globally
        test_client = app.test_client()
        
        # Health check
        resp = test_client.get('/health')
        assert resp.status_code == 200
        assert resp.json["status"] == "healthy"
        
        # Metrics
        resp = test_client.get('/metrics')
        assert resp.status_code == 200
        assert "latency" in resp.json
        
        # Simulate failure
        resp = test_client.post('/simulate/failure')
        assert resp.status_code == 200
        assert resp.json["message"] == "Link failure simulated"
        
        # Clear anomaly
        resp = test_client.post('/clear_anomaly')
        assert resp.status_code == 200
