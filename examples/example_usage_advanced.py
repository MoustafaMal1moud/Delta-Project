"""
DELTA PROJECT - ULTRA-ADVANCED INTEGRATION EXAMPLE
==================================================

This comprehensive demonstration showcases ALL project features working together:
- Structured Randomness Algorithm (SRA) with Perfect Adaptive Cs
- 3 AI Servers with optimized parameters
- GNS3 Network Integration
- SDN Controller (Ryu/os-ken)
- Performance Monitoring with real-time metrics
- Targeted Network Actions
- Distributed AI Cluster
- Advanced Visualization and Reporting

Usage:
    python examples/example_usage_advanced.py
"""

import sys
import os
import time
import json
from datetime import datetime
from collections import defaultdict, Counter
from typing import List, Dict
import threading
import warnings

# Suppress the joblib CPU count warning on Windows
warnings.filterwarnings('ignore', category=UserWarning, module='joblib')
os.environ['LOKY_MAX_CPU_COUNT'] = '4'

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from sra_core import StructuredRandomnessAlgorithm as SRA
from ai_server import AIServer1, AIServer2, AIServer3
from network_monitor import NetworkMetricsSimulator, MetricsCollector
from decision_executor import DecisionExecutor
from performance_monitor import perf_monitor, TimingContext
from config import GNS3_CONFIG, SDN_CONFIG, AI_CLUSTER_CONFIG
from logger import delta_logger

# Optional integrations
try:
    from gns3_client import GNS3Client
    GNS3_AVAILABLE = GNS3_CONFIG['enabled']
except:
    GNS3_AVAILABLE = False

try:
    from sdn_bridge import SDNBridge
    SDN_AVAILABLE = SDN_CONFIG['enabled']
except:
    SDN_AVAILABLE = False

try:
    from ai_cluster import AIClusterClient
    CLUSTER_AVAILABLE = AI_CLUSTER_CONFIG['enabled']
except:
    CLUSTER_AVAILABLE = False


class AdvancedDeltaDemo:
    """
    Ultra-advanced demonstration of Delta Project capabilities
    Integrates ALL features in a realistic network scenario
    """
    
    def __init__(self):
        print("\n" + "="*80)
        print("  DELTA PROJECT - ULTRA-ADVANCED INTEGRATION DEMO")
        print("="*80)
        
        # Core components
        print("\n[1/7] Initializing SRA with Perfect Adaptive Cs (Sigmoid)...")
        self.sra = SRA()
        self.sra.cs_adaptive = True  # Enable perfect adaptive
        print(f"      ✓ SRA ready (Cs={self.sra.cs}, adaptive={self.sra.cs_adaptive})")
        
        # AI Servers
        print("\n[2/7] Initializing AI Server Cluster (Optimized Parameters)...")
        self.ai_servers = [
            AIServer1(),  # Isolation Forest (n_estimators=150)
            AIServer2(),  # LOF (n_neighbors=25)
            AIServer3()   # Statistical (threshold=2.5)
        ]
        print(f"      ✓ {len(self.ai_servers)} AI servers ready")
        
        # Network monitoring
        print("\n[3/7] Initializing Network Monitor...")
        self.simulator = NetworkMetricsSimulator()
        self.metrics_collector = MetricsCollector(use_gns3=GNS3_AVAILABLE)
        print(f"      ✓ Network monitor ready (GNS3={'enabled' if GNS3_AVAILABLE else 'disabled'})")
        
        # Decision executor
        print("\n[4/7] Initializing Decision Executor...")
        self.executor = DecisionExecutor(use_sdn=SDN_AVAILABLE)
        print(f"      ✓ Executor ready (SDN={'enabled' if SDN_AVAILABLE else 'disabled'})")
        
        # Optional: GNS3
        self.gns3_client = None
        self.topology = None
        if GNS3_AVAILABLE:
            print("\n[5/7] Connecting to GNS3...")
            try:
                self.gns3_client = GNS3Client()
                if self.gns3_client.connect():
                    self.topology = self.gns3_client.discover_topology()
                    print(f"      ✓ GNS3 connected ({len(self.topology.get('nodes', []))} nodes)")
                else:
                    print("      ⚠ GNS3 connection failed (continuing in simulation mode)")
                    self.gns3_client = None
            except Exception as e:
                print(f"      ⚠ GNS3 error: {e}")
                self.gns3_client = None
        else:
            print("\n[5/7] GNS3 Integration: Disabled (simulation mode)")
        
        # Optional: SDN
        self.sdn_bridge = None
        if SDN_AVAILABLE:
            print("\n[6/7] Connecting to SDN Controller...")
            try:
                self.sdn_bridge = SDNBridge()
                if self.sdn_bridge.is_connected():
                    switches = self.sdn_bridge.get_switches()
                    print(f"      ✓ SDN connected ({len(switches)} switches)")
                else:
                    print("      ⚠ SDN connection failed")
                    self.sdn_bridge = None
            except Exception as e:
                print(f"      ⚠ SDN error: {e}")
                self.sdn_bridge = None
        else:
            print("\n[6/7] SDN Integration: Disabled")
        
        # Optional: Distributed Cluster
        self.cluster_client = None
        if CLUSTER_AVAILABLE:
            print("\n[7/7] Connecting to Distributed AI Cluster...")
            try:
                self.cluster_client = AIClusterClient()
                print("      ✓ Cluster client ready")
            except Exception as e:
                print(f"      ⚠ Cluster error: {e}")
                self.cluster_client = None
        else:
            print("\n[7/7] Distributed Cluster: Disabled")
        
        # Training data
        print("\n[*] Training AI servers with 150 samples (Parallel)...")
        training_data = [self.simulator.generate_metrics() for _ in range(150)]
        
        import concurrent.futures
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
            futures = [executor.submit(ai.train, training_data) for ai in self.ai_servers]
            concurrent.futures.wait(futures)
            
        print("      ✓ Training complete\n")
        
        # Statistics
        self.stats = defaultdict(int)
        self.decision_history = []
        self.stats = defaultdict(int)
        self.decision_history = []
        self.performance_samples = []

    def _get_local_decisions(self, metrics):
        """Helper for parallel local AI prediction"""
        import concurrent.futures
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
            futures = {executor.submit(ai.propose_decision, metrics): ai for ai in self.ai_servers}
            return [f.result() for f in concurrent.futures.as_completed(futures)]
    
    def run_comprehensive_simulation(self, duration_seconds=60):
        """
        Run a comprehensive simulation combining all features
        
        Args:
            duration_seconds: How long to run the simulation
        """
        print("\n" + "="*80)
        print(f"  STARTING ULTRA-ADVANCED SIMULATION ({duration_seconds}s)")
        print("="*80)
        
        start_time = time.time()
        iteration = 0
        
        # Define realistic attack scenario timeline
        scenario_timeline = [
            (0, None, "Normal Operation"),
            (10, "link_failure", "🔴 Link Failure Detected"),
            (20, None, "Recovery"),
            (30, "ddos_attack", "⚠️  DDoS Attack in Progress"),
            (40, "congestion", "📶 Network Congestion"),
            (50, None, "Returning to Normal"),
        ]
        
        current_scenario_idx = 0
        
        print(f"\nSimulation Timeline:")
        for t, anomaly, desc in scenario_timeline:
            print(f"  {t:3d}s: {desc}")
        print()
        
        try:
            while time.time() - start_time < duration_seconds:
                iteration += 1
                current_time = time.time() - start_time
                
                # Check for scenario changes
                if current_scenario_idx < len(scenario_timeline) - 1:
                    next_time, next_anomaly, next_desc = scenario_timeline[current_scenario_idx + 1]
                    if current_time >= next_time:
                        current_scenario_idx += 1
                        anomaly_type = scenario_timeline[current_scenario_idx][1]
                        desc = scenario_timeline[current_scenario_idx][2]
                        
                        print(f"\n{'='*80}")
                        print(f"  [{int(current_time)}s] {desc}")
                        print(f"{'='*80}\n")
                        
                        if anomaly_type:
                            self.simulator.inject_anomaly(anomaly_type)
                        else:
                            self.simulator.clear_anomaly()
                
                # === STEP 1: Collect Metrics ===
                with TimingContext(perf_monitor, 'metrics_collection'):
                    if self.gns3_client and self.topology:
                        # Use real GNS3 metrics if available
                        metrics = self.metrics_collector.collect_metrics()
                    else:
                        # Use simulated metrics
                        metrics = self.simulator.generate_metrics()
                
                # === STEP 2: AI Analysis ===
                with TimingContext(perf_monitor, 'ai_inference_time'):
                    if self.cluster_client:
                        # Use distributed cluster
                        try:
                            cluster_decision = self.cluster_client.get_decisions(metrics)
                            ai_decisions = cluster_decision if cluster_decision else self._get_local_decisions(metrics)
                        except:
                            # Fallback to local
                            ai_decisions = self._get_local_decisions(metrics)
                    else:
                        # Use local AI servers (Parallel)
                        ai_decisions = self._get_local_decisions(metrics)
                
                # === STEP 3: Calculate Entropy ===
                entropy = self.sra.calculate_entropy(metrics)
                
                # === STEP 4: SRA Decision (with Perfect Adaptive Cs) ===
                with TimingContext(perf_monitor, 'sra_processing_time'):
                    final_decision, metadata = self.sra.make_decision(ai_decisions, entropy)
                
                # === STEP 5: Execute Decision ===
                execution_result = None
                if final_decision != "normal":
                    with TimingContext(perf_monitor, 'executor_time'):
                        if self.sdn_bridge and metadata.get('target'):
                            # Use SDN for targeted action
                            execution_result = self.sdn_bridge.execute_action(
                                final_decision, 
                                metadata.get('target')
                            )
                        else:
                            # Use standard executor
                            execution_result = self.executor.execute(final_decision, metadata)
                
                # === STEP 6: Record Statistics ===
                self.stats['total_iterations'] += 1
                self.stats[f'decision_{final_decision}'] += 1
                if execution_result and execution_result.get('success'):
                    self.stats['actions_executed'] += 1
                
                # Record decision for analysis
                self.decision_history.append({
                    'timestamp': time.time(),
                    'iteration': iteration,
                    'entropy': entropy,
                    'adaptive_cs': self.sra.cs,
                    'ai_decisions': [d['decision'] for d in ai_decisions],
                    'final_decision': final_decision,
                    'target': metadata.get('target'),
                    'executed': execution_result is not None
                })
                
                # === STEP 7: Real-time Reporting ===
                if iteration % 10 == 0:
                    self._print_realtime_status(iteration, entropy, ai_decisions, final_decision, metadata)
                
                # Throttle to ~2 iterations/second
                time.sleep(0.5)
        
        except KeyboardInterrupt:
            print("\n\nSimulation interrupted by user.")
        
        print("\n" + "="*80)
        print("  SIMULATION COMPLETE")
        print("="*80)
        
        self._print_comprehensive_report()
    
    def _print_realtime_status(self, iteration, entropy, ai_decisions, final_decision, metadata):
        """Print real-time status during simulation"""
        ai_votes = [d['decision'] for d in ai_decisions]
        ai_agreement = ai_votes.count(final_decision) / len(ai_votes) * 100
        
        status = (
            f"[{iteration:03d}] "
            f"Entropy:{entropy:.2f} | "
            f"Cs:{self.sra.cs:.2f} | "
            f"AI:[{','.join(ai_votes)}] | "
            f"SRA:{final_decision:8s} | "
            f"Agreement:{ai_agreement:.0f}%"
        )
        
        if metadata.get('target') and metadata['target'] != 'network':
            status += f" | Target:{metadata['target']}"
        
        print(status)
    
    def _print_comprehensive_report(self):
        """Print ultra-detailed analysis report"""
        print("\n")
        print("╔" + "="*78 + "╗")
        print("║" + " "*20 + "COMPREHENSIVE ANALYSIS REPORT" + " "*29 + "║")
        print("╚" + "="*78 + "╝")
        
        # === Decision Statistics ===
        print("\n📊 DECISION STATISTICS")
        print("-" * 80)
        total = self.stats['total_iterations']
        for decision in ['normal', 'reroute', 'block', 'throttle']:
            count = self.stats.get(f'decision_{decision}', 0)
            pct = count / total * 100 if total > 0 else 0
            bar = "█" * int(pct / 2)
            print(f"  {decision:10s}: {count:4d} ({pct:5.1f}%) {bar}")
        
        print(f"\n  Total Actions Executed: {self.stats.get('actions_executed', 0)}")
        
        # === Performance Metrics ===
        print("\n⚡ PERFORMANCE METRICS")
        print("-" * 80)
        all_stats = perf_monitor.get_all_stats()
        for metric_name, stats in all_stats.items():
            if stats and stats['count'] > 0:
                print(f"  {metric_name:25s}: "
                      f"avg={stats['mean']:6.2f}ms | "
                      f"median={stats['median']:6.2f}ms | "
                      f"min={stats['min']:6.2f}ms | "
                      f"max={stats['max']:6.2f}ms")
        
        # Calculate total decision latency
        total_latency = sum(
            all_stats.get(m, {}).get('mean', 0) 
            for m in ['ai_inference_time', 'sra_processing_time', 'executor_time']
        )
        print(f"\n  Total Avg Decision Latency: {total_latency:.2f}ms")
        print(f"  Throughput: {1000/total_latency:.1f} decisions/second" if total_latency > 0 else "")
        
        # === Adaptive Cs Analysis ===
        print("\n🎲 ADAPTIVE Cs BEHAVIOR (Sigmoid)")
        print("-" * 80)
        cs_values = [d['adaptive_cs'] for d in self.decision_history]
        if cs_values:
            import statistics
            print(f"  Mean Cs:   {statistics.mean(cs_values):.3f}")
            print(f"  Median Cs: {statistics.median(cs_values):.3f}")
            print(f"  Min Cs:    {min(cs_values):.3f}")
            print(f"  Max Cs:    {max(cs_values):.3f}")
            print(f"  StdDev:    {statistics.stdev(cs_values):.3f}" if len(cs_values) > 1 else "")
        
        # === Entropy Analysis ===
        print("\n🌪 NETWORK ENTROPY ANALYSIS")
        print("-" * 80)
        entropy_values = [d['entropy'] for d in self.decision_history]
        if entropy_values:
            import statistics
            print(f"  Mean Entropy:   {statistics.mean(entropy_values):.3f}")
            print(f"  Peak Entropy:   {max(entropy_values):.3f}")
            print(f"  Lowest Entropy: {min(entropy_values):.3f}")
        
        # === AI Agreement Analysis ===
        print("\n🤝 AI SERVER AGREEMENT")
        print("-" * 80)
        agreement_counts = defaultdict(int)
        for record in self.decision_history:
            ai_votes = record['ai_decisions']
            most_common = Counter(ai_votes).most_common(1)[0][1]
            agreement_pct = most_common / len(ai_votes)
            agreement_counts[agreement_pct] += 1
        
        print(f"  Unanimous (100%):   {agreement_counts.get(1.0, 0)} times")
        print(f"  Majority (66-99%):  {sum(v for k,v in agreement_counts.items() if 0.66 <= k < 1.0)} times")
        print(f"  Split (33-65%):     {sum(v for k,v in agreement_counts.items() if k < 0.66)} times")
        
        # === Targeted Actions ===
        print("\n🎯 TARGETED ACTIONS")
        print("-" * 80)
        targeted = [d for d in self.decision_history if d.get('target') and d['target'] != 'network']
        if targeted:
            target_counts = Counter(d['target'] for d in targeted)
            print(f"  Total Targeted Actions: {len(targeted)}")
            print(f"\n  Top Targets:")
            for target, count in target_counts.most_common(5):
                print(f"    {target:20s}: {count} times")
        else:
            print("  No targeted actions (all network-wide)")
        
        # === Integration Status ===
        print("\n🔌 INTEGRATION STATUS")
        print("-" * 80)
        print(f"  GNS3:         {'✓ Connected' if self.gns3_client else '✗ Disabled/Unavailable'}")
        print(f"  SDN:          {'✓ Connected' if self.sdn_bridge else '✗ Disabled/Unavailable'}")
        print(f"  AI Cluster:   {'✓ Connected' if self.cluster_client else '✗ Disabled/Unavailable'}")
        print(f"  Perf Monitor: {'✓ Active' if perf_monitor else '✗ Inactive'}")
        
        print("\n" + "="*80)
        print("  ✓ Analysis Complete - System Operating at Maximum Capacity")
        print("="*80 + "\n")


def main():
    """Main entry point for ultra-advanced demo"""
    try:
        demo = AdvancedDeltaDemo()
        
        print("\nReady to start ultra-advanced simulation.")
        print("This will run a 60-second comprehensive demo using ALL features.\n")
        
        input("Press ENTER to begin...")
        
        demo.run_comprehensive_simulation(duration_seconds=60)
        
    except KeyboardInterrupt:
        print("\n\nDemo terminated by user.")
    except Exception as e:
        print(f"\n\nError: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
