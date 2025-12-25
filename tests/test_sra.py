"""
Unit tests for Structured Randomness Algorithm (SRA)
Covers Core Loop, Energy Conservation (Eq 12), and Bounded Stability (Thm 5.1)
"""

import pytest
import sys
import os
import math
from typing import Dict

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from sra_core import StructuredRandomnessAlgorithm
from config import SRA_CONFIG

class TestSRA:
    
    @pytest.fixture
    def sra(self):
        return StructuredRandomnessAlgorithm()
        
    def test_initialization(self, sra):
        assert sra.cs == SRA_CONFIG["cs"]
        assert sra.delay_min == SRA_CONFIG["delay_min_ms"]
        # energy_threshold is not a class attribute upon init, but tracked in metrics/logic
        
    def test_entropy_calculation(self, sra):
        metrics = {
            "latency": 50.0,
            "bandwidth": 80.0,
            "packet_loss": 0.1
        }
        entropy = sra.calculate_entropy(metrics)
        assert 0.0 <= entropy <= 1.0
        
        # Zero entropy case (perfect stability)
        zero_metrics = {"latency": 0, "bandwidth": 0, "packet_loss": 0}
        # Note: Depending on normal ranges in config, 0 might still deviate if range is (10, 50)
        # Check config: latency norm is (10, 50). So 0 is deviation!
        # Let's use metrics within normal range
        normal_metrics = {"latency": 20, "bandwidth": 90, "packet_loss": 0.1}
        assert sra.calculate_entropy(normal_metrics) == 0.0

    def test_cs_adaptation_algorithm_1(self, sra):
        """Test Adaptive Cs (Algorithm 1)"""
        sra.cs_adaptive = True
        
        # _adapt_cs takes (entropy). High entropy -> High Cs.
        
        # 1. Low entropy -> decrease Cs
        sra.cs = 0.5
        new_cs = sra._adapt_cs(entropy=0.0)
        assert new_cs < 0.5
        
        # 2. High entropy -> increase Cs
        sra.cs = 0.5
        new_cs = sra._adapt_cs(entropy=1.0)
        assert new_cs > 0.5
        
    def test_energy_conservation_eq_12(self, sra):
        """Test Energy Conservation (Equation 12)"""
        # _calculate_energy(delay_ms: int, entropy: float)
        
        energy = sra._calculate_energy(delay_ms=100, entropy=0.5)
        assert isinstance(energy, float)
        assert energy > 0
        
        # Higher delay should mean higher energy
        energy_high_delay = sra._calculate_energy(delay_ms=500, entropy=0.5)
        assert energy_high_delay > energy
        
    def test_bounded_stability_theorem_5_1(self, sra):
        """Test Bounded Stability (Theorem 5.1)"""
        # _check_stability_bound(weights: List[float], delay_ms: int)
        
        weights = [0.33, 0.33, 0.34]
        bound = sra._check_stability_bound(weights, delay_ms=100)
        
        assert isinstance(bound, float)
        assert bound > 0
        
        # Higher delay increases bound (L2 term)
        bound_high_delay = sra._check_stability_bound(weights, delay_ms=500)
        assert bound_high_delay > bound
        
    def test_make_decision_full_flow(self, sra):
        ai_decisions = [
            {"decision": "block", "metadata": {"score": 0.9}}, 
            {"decision": "throttle", "metadata": {"score": 0.7}}, 
            {"decision": "normal", "metadata": {"score": 0.6}}
        ]
        
        decision, metadata = sra.make_decision(ai_decisions, entropy=0.6)
        
        assert decision in ["block", "throttle", "normal"]
        assert "cs" in metadata
        assert "energy" in metadata
        assert "stability_bound" in metadata
        
    def test_decision_consistency(self, sra):
        """Test consistency when Cs=0 (Deterministic N(s_t))"""
        sra.cs = 0.0
        sra.perturbation_factor = 0.0
        
        # Make one decision overwhelmingly weighty
        ai_decisions = [{"decision": "block", "metadata": {"score": 1.0}}]
        
        # Should always pick block if it's the only one and Cs=0
        d1, _ = sra.make_decision(ai_decisions, entropy=0.0)
        d2, _ = sra.make_decision(ai_decisions, entropy=0.0)
        
        assert d1 == "block"
        assert d2 == "block"
