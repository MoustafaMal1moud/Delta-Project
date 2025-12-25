"""
Unit tests for AI Servers (PyTorch Implementation)
"""

import pytest
import sys
import os
import numpy as np
import torch
import shutil
from pathlib import Path

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from ai_server import AIServer1, AIServer2, AIServer3
from config import BASE_DIR, DECISION_NORMAL, DECISION_BLOCK, DECISION_REROUTE, DECISION_THROTTLE

class TestAIServers:
    
    @pytest.fixture(autouse=True)
    def setup_teardown(self):
        # Setup: Create temp model directory
        model_dir = BASE_DIR / "src" / "models"
        backup_dir = BASE_DIR / "src" / "models_backup"
        
        # Backup existing models if any (to avoid overwriting production models)
        if model_dir.exists():
            if not backup_dir.exists():
                shutil.copytree(model_dir, backup_dir)
        else:
            model_dir.mkdir(parents=True, exist_ok=True)
            
        yield
        
        # Teardown: Restore models
        if backup_dir.exists():
            shutil.rmtree(model_dir)
            shutil.copytree(backup_dir, model_dir)
            shutil.rmtree(backup_dir)
    
    @pytest.fixture
    def dummy_data(self):
        """Generate dummy data for testing"""
        np.random.seed(42)
        # 100 samples, 64 features (default input_dim)
        X = np.random.randn(100, 64)
        # Binary labels
        y = np.random.randint(0, 2, 100)
        return X, y

    def test_ai_server_1_autoencoder(self, dummy_data):
        """Test AI Server 1 (Autoencoder) training and prediction"""
        X, _ = dummy_data
        
        # Initialize
        ai = AIServer1(input_dim=64)
        assert not ai.is_trained
        
        # Train
        ai.train(X, epochs=5) # Short training for test
        assert ai.is_trained
        assert ai.threshold is not None
        
        # Predict Normal (reconstruction error should be low on trained data)
        # Note: Autoencoder might not learn perfectly in 5 epochs on random noise,
        # but the threshold logic adapts.
        decision, score = ai.predict(X[0:1])
        assert decision in [DECISION_NORMAL, DECISION_REROUTE, DECISION_BLOCK]
        assert 0.0 <= score <= 1.0
        
        # Predict Anomaly (add large noise)
        anomaly = X[0:1] + 10.0
        decision, score = ai.predict(anomaly)
        # Should be anomaly
        assert decision in [DECISION_REROUTE, DECISION_BLOCK, DECISION_THROTTLE]

    def test_ai_server_2_deep_autoencoder(self, dummy_data):
        """Test AI Server 2 (Deep Autoencoder)"""
        X, _ = dummy_data
        ai = AIServer2(input_dim=64)
        
        # Train
        ai.train(X, epochs=5)
        assert ai.is_trained
        
        # Predict
        decision, score = ai.predict(X[0:1])
        assert isinstance(decision, str)
        assert isinstance(score, (float, np.floating))

    def test_ai_server_3_classifier(self, dummy_data):
        """Test AI Server 3 (Neural Classifier)"""
        X, y = dummy_data
        ai = AIServer3(input_dim=64, num_classes=2)
        
        # Train
        ai.train(X, y, epochs=5)
        assert ai.is_trained
        
        # Predict
        decision, score = ai.predict(X[0:1])
        assert decision in [DECISION_NORMAL, DECISION_BLOCK, DECISION_REROUTE, DECISION_THROTTLE]
        # Classifier score is confidence (0-1)
        assert 0.0 <= score <= 1.0

    def test_propose_decision_integration(self, dummy_data):
        """Test the propose_decision wrapper"""
        X, _ = dummy_data
        ai = AIServer1(input_dim=64)
        ai.train(X, epochs=1)
        
        metrics = {
            "features": X[0].tolist(),
            "target": "server1"
        }
        
        result = ai.propose_decision(metrics)
        assert "decision" in result
        assert "metadata" in result
        assert result["metadata"]["server"] == ai.server_name
        assert result["metadata"]["score"] >= 0.0

    def test_untrained_fallback(self):
        """Test behavior when untrained"""
        ai = AIServer1(input_dim=64)
        # Ensure model file doesn't exist for this test context (handled by setup/teardown partially, 
        # but we need to be sure load_model fails)
        if os.path.exists(ai.model_path):
            os.remove(ai.model_path)
            
        metrics = {"features": np.zeros((1, 64)).tolist()}
        result = ai.propose_decision(metrics)
        assert result["decision"] == DECISION_NORMAL
