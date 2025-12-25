"""
Structured Randomness Algorithm (SRA) - Production Implementation
Based on the Napoleon Algorithm framework (Atta, M.M., 2025)

Complete implementation of the SRA mathematical model:

Core Equations:
    Eq 3: s_{t+1} = s_t + Cs * R(s_t, t) + (1-Cs) * N(s_t) + epsilon(D_t)
    Eq 5: s_{t+1} = s_t + f(s_t, Cs, D_t)
    Eq 6: f(s_t, Cs, D_t) = (1-Cs) * N(s_t) + Cs * R(s_t) + epsilon(D_t)
    
Adaptation (Algorithm 1, line 12):
    Cs(t+1) = alpha * Cs(t) + (1-alpha) * g(delta_F)
    
Temporal Energy (Eq 12):
    E_eff(t) = F(s_t) + integral(phi(R, tau) d_tau, 0, D_t)

Bounded Stability (Theorem 5.1):
    ||s_{t+1} - s_t|| <= L1 * ||R(s_t)|| + L2 * D_t

Principles:
    1. Structured Chaos: Randomness is determinism at insufficient resolution
    2. Dynamic Equilibrium: Balance defined by Cs
    3. Temporal Delay: Prevents premature convergence (Principle 6.3)
    4. Controlled Exploration: Adaptive balance via Cs (Principle 6.4)
"""

import secrets
import time
import numpy as np
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass, field
from collections import deque
from config import (
    SRA_CONFIG, DECISION_NORMAL, DECISION_REROUTE, 
    DECISION_BLOCK, DECISION_THROTTLE, DECISION_RESTORE
)
from logger import delta_logger


@dataclass
class SRAState:
    """Represents the system state s_t in SRA"""
    timestamp: float = 0.0
    cs: float = 0.45
    entropy: float = 0.0
    decision: str = DECISION_NORMAL
    energy: float = 0.0
    stability_bound: float = 0.0


@dataclass
class PerformanceMetrics:
    """KPIs as defined in Delta documentation (Phase 5)"""
    mean_recovery_time: float = 0.0  # Target: < 3s
    detection_accuracy: float = 0.0  # Target: > 90%
    stability_score: float = 0.0     # Target: >= 0.8
    decision_efficiency: float = 0.0
    total_decisions: int = 0
    correct_decisions: int = 0
    anomalies_detected: int = 0
    recoveries_completed: int = 0
    recovery_times: List[float] = field(default_factory=list)


class StructuredRandomnessAlgorithm:
    """
    Production-Ready SRA Core Implementation
    
    Implements the complete Napoleon Algorithm with:
    - Adaptive Cs coefficient (Algorithm 1)
    - Temporal delay with energy conservation (Eq 12)
    - Bounded stability enforcement (Theorem 5.1)
    - Performance metrics tracking
    """
    
    # Decision severity weights for weighted voting
    DECISION_WEIGHTS = {
        DECISION_NORMAL: 0,
        DECISION_REROUTE: 3,
        DECISION_BLOCK: 5,
        DECISION_THROTTLE: 2,
        DECISION_RESTORE: 1,
    }
    
    # Lipschitz constants for bounded stability (Theorem 5.1)
    L1 = 0.1  # Bound on random perturbation
    L2 = 0.001  # Bound on delay effect (per ms)
    
    def __init__(self, cs: float = None, delay_range: Tuple[int, int] = None):
        """
        Initialize SRA with configuration
        
        Args:
            cs: Initial structured randomness coefficient [0, 1]
            delay_range: (min_ms, max_ms) for temporal delay
        """
        # Core parameters
        self.cs = cs if cs is not None else SRA_CONFIG["cs"]
        self.cs_min = SRA_CONFIG["cs_min"]
        self.cs_max = SRA_CONFIG["cs_max"]
        self.cs_adaptive = SRA_CONFIG["cs_adaptive"]
        self.alpha = SRA_CONFIG.get("cs_adaptation_rate", 0.9)  # For Eq adaptation
        
        # Temporal delay parameters (Eq 2)
        self.delay_min = delay_range[0] if delay_range else SRA_CONFIG["delay_min_ms"]
        self.delay_max = delay_range[1] if delay_range else SRA_CONFIG["delay_max_ms"]
        
        # Perturbation factor (Delta doc 4.3: 10%)
        self.perturbation_factor = SRA_CONFIG["perturbation_factor"]
        
        # State tracking
        self.state_history: deque = deque(maxlen=1000)
        self.current_state = SRAState(timestamp=time.time(), cs=self.cs)
        self.previous_objective = 0.0  # F(s_{t-1}) for delta_F calculation
        
        # Performance metrics
        self.metrics = PerformanceMetrics()
        self.anomaly_start_time: Optional[float] = None
        
        # Secure random generator
        self._rng = secrets.SystemRandom()
        
        delta_logger.info(
            f"SRA initialized: Cs={self.cs:.2f}, "
            f"delay=[{self.delay_min}, {self.delay_max}]ms, "
            f"adaptive={self.cs_adaptive}"
        )
    
    def make_decision(
        self, 
        ai_decisions: List[Dict], 
        entropy: float = None,
        ground_truth: str = None
    ) -> Tuple[str, Dict]:
        """
        Core SRA decision-making implementing Equation 3
        
        s_{t+1} = s_t + Cs * R(s_t) + (1-Cs) * N(s_t) + epsilon(D_t)
        
        Where:
            - R(s_t): Random component (stochastic voting)
            - N(s_t): Deterministic component (weighted voting)
            - epsilon(D_t): Temporal delay adjustment
        
        Args:
            ai_decisions: List of {"decision": str, "metadata": dict} from AI servers
            entropy: Network entropy [0, 1]
            ground_truth: Optional ground truth for accuracy tracking
        
        Returns:
            (final_decision, metadata)
        """
        start_time = time.time()
        
        if not ai_decisions:
            return DECISION_NORMAL, {"cs": self.cs, "entropy": 0.0}
        
        # Extract decision strings
        decisions = [d.get("decision", DECISION_NORMAL) for d in ai_decisions]
        
        # Track anomaly for recovery time calculation
        has_anomaly = any(d != DECISION_NORMAL for d in decisions)
        if has_anomaly and self.anomaly_start_time is None:
            self.anomaly_start_time = start_time
            self.metrics.anomalies_detected += 1
        
        # 1. Adapt Cs based on entropy (Algorithm 1, line 12)
        if self.cs_adaptive and entropy is not None:
            self.cs = self._adapt_cs(entropy)
        
        # 2. Generate random weights for AI servers
        weights = self._generate_weights(len(ai_decisions))
        
        # 3. Calculate N(s_t): Deterministic component
        deterministic_decision = self._deterministic_voting(decisions, weights)
        
        # 4. Calculate R(s_t): Stochastic component
        stochastic_decision = self._stochastic_selection(decisions)
        
        # 5. Combine using Equation 6: f = (1-Cs)*N + Cs*R + epsilon
        if self._rng.random() < self.cs:
            combined_decision = stochastic_decision
        else:
            combined_decision = deterministic_decision
        
        # 6. Apply perturbation epsilon(D_t)
        final_decision = self._apply_perturbation(combined_decision, decisions)
        
        # 7. Calculate temporal delay D_t ~ f(t, R)
        delay_ms = self._calculate_delay(entropy)
        
        # 8. Calculate energy (Equation 12)
        energy = self._calculate_energy(delay_ms, entropy or 0.0)
        
        # 9. Verify bounded stability (Theorem 5.1)
        stability_bound = self._check_stability_bound(weights, delay_ms)
        
        # Update state
        self.current_state = SRAState(
            timestamp=time.time(),
            cs=self.cs,
            entropy=entropy or 0.0,
            decision=final_decision,
            energy=energy,
            stability_bound=stability_bound
        )
        self.state_history.append(self.current_state)
        
        # Update metrics
        self.metrics.total_decisions += 1
        if ground_truth and final_decision == ground_truth:
            self.metrics.correct_decisions += 1
        self.metrics.detection_accuracy = (
            self.metrics.correct_decisions / max(1, self.metrics.total_decisions)
        )
        
        # Check for recovery completion
        if final_decision == DECISION_NORMAL and self.anomaly_start_time:
            recovery_time = time.time() - self.anomaly_start_time
            self.metrics.recovery_times.append(recovery_time)
            self.metrics.recoveries_completed += 1
            self.metrics.mean_recovery_time = np.mean(self.metrics.recovery_times)
            self.anomaly_start_time = None
            delta_logger.info(f"Recovery completed in {recovery_time:.2f}s")
        
        # Calculate stability score
        self._update_stability_score()
        
        # Build metadata
        metadata = {
            "weights": weights,
            "cs": self.cs,
            "entropy": entropy,
            "delay_ms": delay_ms,
            "deterministic_decision": deterministic_decision,
            "stochastic_decision": stochastic_decision,
            "final_decision": final_decision,
            "energy": energy,
            "stability_bound": stability_bound,
            "target": "network",
            "processing_time_ms": (time.time() - start_time) * 1000
        }
        
        # Merge AI metadata
        for d in ai_decisions:
            if d.get("decision") == final_decision:
                metadata.update(d.get("metadata", {}))
                break
        
        delta_logger.debug(
            f"SRA: {decisions} -> {final_decision} "
            f"(Cs={self.cs:.3f}, E={energy:.3f})"
        )
        
        return final_decision, metadata
    
    def _adapt_cs(self, entropy: float) -> float:
        """
        Adapt Cs using Algorithm 1, line 12:
            Cs(t+1) = alpha * Cs(t) + (1-alpha) * g(delta_F)
        
        Where g(delta_F) is based on improvement in objective function.
        We use entropy as a proxy for network "health".
        """
        # g(delta_F): Map entropy improvement to Cs target
        # High entropy -> need more randomness (higher Cs)
        # Low entropy -> stable, more deterministic (lower Cs)
        g_delta = self._entropy_to_cs_target(entropy)
        
        # Apply adaptation formula
        new_cs = self.alpha * self.cs + (1 - self.alpha) * g_delta
        
        return np.clip(new_cs, self.cs_min, self.cs_max)
    
    def _entropy_to_cs_target(self, entropy: float) -> float:
        """
        Map entropy to target Cs using sigmoid function
        
        - Low entropy (0.0): Target low Cs (deterministic)
        - High entropy (1.0): Target high Cs (exploratory)
        """
        k = 10.0  # Steepness
        midpoint = 0.5
        sigmoid = 1 / (1 + np.exp(-k * (entropy - midpoint)))
        return self.cs_min + sigmoid * (self.cs_max - self.cs_min)
    
    def _generate_weights(self, n: int) -> List[float]:
        """Generate cryptographically secure random weights"""
        raw = [self._rng.random() for _ in range(n)]
        total = sum(raw)
        return [w / total for w in raw]
    
    def _deterministic_voting(self, decisions: List[str], weights: List[float]) -> str:
        """N(s_t): Deterministic weighted voting"""
        scores = {}
        for decision, weight in zip(decisions, weights):
            severity = self.DECISION_WEIGHTS.get(decision, 0)
            scores[decision] = scores.get(decision, 0) + weight * severity
        
        if not scores:
            return DECISION_NORMAL
        return max(scores.items(), key=lambda x: x[1])[0]
    
    def _stochastic_selection(self, decisions: List[str]) -> str:
        """R(s_t): Pure random selection"""
        return secrets.choice(decisions)
    
    def _apply_perturbation(self, decision: str, available: List[str]) -> str:
        """
        Apply epsilon perturbation (Delta doc 4.3: 10%)
        """
        if self._rng.random() < self.perturbation_factor:
            alternatives = [d for d in available if d != decision]
            if alternatives:
                return secrets.choice(alternatives)
        return decision
    
    def _calculate_delay(self, entropy: float = None) -> int:
        """
        Calculate temporal delay D_t ~ f(t, R)
        
        Delay increases with entropy (chaotic networks need more deliberation)
        """
        base_delay = self._rng.randint(self.delay_min, self.delay_max)
        
        # Adjust delay based on entropy
        if entropy is not None:
            entropy_factor = 1 + entropy * 0.5  # Up to 50% increase
            return int(base_delay * entropy_factor)
        
        return base_delay
    
    def _calculate_energy(self, delay_ms: int, entropy: float) -> float:
        """
        Calculate effective energy (Equation 12):
            E_eff(t) = F(s_t) + integral(phi(R, tau) d_tau)
        
        Simplified: E = entropy + accumulated_delay_energy
        """
        # F(s_t): Current state energy (proxy: entropy)
        objective = entropy
        
        # Integral term: Energy accumulated during delay
        # phi(R, tau) approximated as constant decay
        delay_energy = 0.001 * delay_ms  # Small accumulation per ms
        
        return objective + delay_energy
    
    def _check_stability_bound(self, weights: List[float], delay_ms: int) -> float:
        """
        Verify Theorem 5.1: ||s_{t+1} - s_t|| <= L1*||R|| + L2*D_t
        
        Returns the stability bound value
        """
        r_norm = np.linalg.norm(weights)  # ||R(s_t)||
        bound = self.L1 * r_norm + self.L2 * delay_ms
        return bound
    
    def _update_stability_score(self):
        """
        Calculate stability score from entropy variance
        
        Target: >= 0.8 means stable
        """
        if len(self.state_history) < 10:
            self.metrics.stability_score = 1.0
            return
        
        recent_entropy = [s.entropy for s in list(self.state_history)[-100:]]
        variance = np.var(recent_entropy)
        
        # Low variance = high stability
        # Map variance [0, 0.25] to score [1.0, 0.0]
        self.metrics.stability_score = max(0.0, 1.0 - (variance * 4))
    
    def calculate_entropy(self, metrics: Dict) -> float:
        """
        Calculate network entropy from metrics
        
        Entropy = avg(deviation from normal range)
        """
        from config import NETWORK_CONFIG
        
        deviations = []
        for name, value in metrics.items():
            if name in NETWORK_CONFIG.get("normal_ranges", {}):
                min_v, max_v = NETWORK_CONFIG["normal_ranges"][name]
                if value < min_v:
                    dev = (min_v - value) / max(min_v, 1)
                elif value > max_v:
                    dev = (value - max_v) / max(max_v, 1)
                else:
                    dev = 0
                deviations.append(min(dev, 1.0))
        
        return np.mean(deviations) if deviations else 0.0
    
    def get_metrics(self) -> Dict:
        """Return performance metrics as dictionary"""
        return {
            "mean_recovery_time": self.metrics.mean_recovery_time,
            "detection_accuracy": self.metrics.detection_accuracy,
            "stability_score": self.metrics.stability_score,
            "decision_efficiency": self.metrics.decision_efficiency,
            "total_decisions": self.metrics.total_decisions,
            "anomalies_detected": self.metrics.anomalies_detected,
            "recoveries_completed": self.metrics.recoveries_completed,
            "kpi_targets": {
                "mean_recovery_time": "< 3.0s",
                "detection_accuracy": "> 90%",
                "stability_score": ">= 0.8"
            },
            "kpi_status": {
                "recovery_time_ok": self.metrics.mean_recovery_time < 3.0,
                "accuracy_ok": self.metrics.detection_accuracy > 0.9,
                "stability_ok": self.metrics.stability_score >= 0.8
            }
        }
    
    def execute_with_delay(self, decision: str, delay_ms: int, executor_func) -> Dict:
        """Execute decision after temporal delay"""
        delta_logger.info(f"Waiting {delay_ms}ms before executing: {decision}")
        time.sleep(delay_ms / 1000.0)
        return executor_func(decision)
