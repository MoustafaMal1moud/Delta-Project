"""
Advanced Example Usage of Delta Project Components

Demonstrates:
1. Basic SRA usage with parameter analysis
2. AI server comparison and performance analysis
3. Advanced anomaly scenarios
4. Statistical analysis and performance metrics
5. Parameter tuning (Cs optimization)
6. Multi-run simulations with visualization
7. GNS3 integration demo (if available)
8. Targeted Network Actions (New)
9. Distributed AI Cluster (New)
10. System Benchmarking
"""

import sys
import os
import time
from collections import defaultdict, Counter
from typing import List, Dict, Tuple
import json
import random
import warnings

# Suppress the joblib CPU count warning on Windows
warnings.filterwarnings('ignore', category=UserWarning, module='joblib')
os.environ['LOKY_MAX_CPU_COUNT'] = '4'  # Set to your CPU core count

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from sra_core import StructuredRandomnessAlgorithm
from ai_server import AIServer1, AIServer2, AIServer3
from network_monitor import NetworkMetricsSimulator, MetricsCollector
from decision_executor import DecisionExecutor
from config import GNS3_CONFIG, SDN_CONFIG, AI_CLUSTER_CONFIG


class PerformanceAnalyzer:
    """Analyzes performance metrics from simulations"""
    
    def __init__(self):
        self.metrics = {
            'decisions': [],
            'response_times': [],
            'entropy_values': [],
            'ai_agreements': [],
            'action_success_rate': []
        }
    
    def record_decision(self, metadata: Dict):
        """Record a decision for analysis"""
        self.metrics['decisions'].append(metadata.get('final_decision'))
        self.metrics['response_times'].append(metadata.get('delay_ms', 0))
        self.metrics['entropy_values'].append(metadata.get('entropy', 0))
        
        # Calculate AI agreement
        ai_decisions = metadata.get('ai_decisions', [])
        # Extract decision strings if they are dicts
        decision_strings = [d.get("decision") if isinstance(d, dict) else d for d in ai_decisions]
        
        if decision_strings:
            most_common = Counter(decision_strings).most_common(1)[0][1]
            agreement = most_common / len(decision_strings)
            self.metrics['ai_agreements'].append(agreement)
    
    def get_statistics(self) -> Dict:
        """Calculate comprehensive statistics"""
        import numpy as np
        
        stats = {}
        
        # Decision distribution
        decision_counts = Counter(self.metrics['decisions'])
        stats['decision_distribution'] = dict(decision_counts)
        
        # Response time statistics
        if self.metrics['response_times']:
            stats['response_time'] = {
                'mean': np.mean(self.metrics['response_times']),
                'std': np.std(self.metrics['response_times']),
                'min': np.min(self.metrics['response_times']),
                'max': np.max(self.metrics['response_times'])
            }
        
        # Entropy statistics
        if self.metrics['entropy_values']:
            stats['entropy'] = {
                'mean': np.mean(self.metrics['entropy_values']),
                'std': np.std(self.metrics['entropy_values'])
            }
        
        # AI agreement statistics
        if self.metrics['ai_agreements']:
            stats['ai_agreement'] = {
                'mean': np.mean(self.metrics['ai_agreements']),
                'unanimous_count': sum(1 for x in self.metrics['ai_agreements'] if x == 1.0)
            }
        
        return stats
    
    def print_report(self):
        """Print comprehensive performance report"""
        stats = self.get_statistics()
        
        print("\n" + "="*70)
        print("PERFORMANCE ANALYSIS REPORT")
        print("="*70)
        
        print("\nDecision Distribution:")
        for decision, count in stats.get('decision_distribution', {}).items():
            print(f"  {decision:15s}: {count:3d} ({count/len(self.metrics['decisions'])*100:.1f}%)")
        
        print("\nResponse Time Statistics:")
        rt = stats.get('response_time', {})
        print(f"  Mean:   {rt.get('mean', 0):.2f} ms")
        print(f"  Std:    {rt.get('std', 0):.2f} ms")
        print(f"  Min:    {rt.get('min', 0):.2f} ms")
        print(f"  Max:    {rt.get('max', 0):.2f} ms")
        
        print("\nNetwork Entropy Statistics:")
        ent = stats.get('entropy', {})
        print(f"  Mean:   {ent.get('mean', 0):.3f}")
        print(f"  Std:    {ent.get('std', 0):.3f}")
        
        print("\nAI Server Agreement:")
        agree = stats.get('ai_agreement', {})
        print(f"  Average Agreement: {agree.get('mean', 0)*100:.1f}%")
        print(f"  Unanimous Decisions: {agree.get('unanimous_count', 0)}")
        
        print("="*70 + "\n")


def example_1_sra_parameter_analysis():
    """Example 1: Analyze SRA with different Cs values"""
    print("="*70)
    print("Example 1: SRA Parameter Analysis (Cs Coefficient)")
    print("="*70)
    
    cs_values = [0.0, 0.25, 0.5, 0.75, 1.0]
    ai_decisions = [{"decision": "reroute"}, {"decision": "block"}, {"decision": "normal"}, {"decision": "throttle"}, {"decision": "reroute"}]
    
    print("\nTesting with AI decisions:", [d["decision"] for d in ai_decisions])
    print(f"\nRunning 100 trials for each Cs value...\n")
    
    results = {}
    
    for cs in cs_values:
        sra = StructuredRandomnessAlgorithm(cs=cs)
        decision_dist = defaultdict(int)
        
        # Run multiple trials
        for _ in range(100):
            final_decision, metadata = sra.make_decision(ai_decisions, entropy=0.5)
            decision_dist[final_decision] += 1
        
        results[cs] = dict(decision_dist)
        
        print(f"Cs = {cs:.2f}:")
        for decision, count in sorted(decision_dist.items(), key=lambda x: x[1], reverse=True):
            print(f"  {decision:10s}: {count:3d} times ({count}%)")
        print()
    
    print("\nAnalysis:")
    print("  - Cs = 0.0: Fully deterministic (same decision every time)")
    print("  - Cs = 1.0: Fully random (uniform distribution)")
    print("  - Cs = 0.45: Balanced structured randomness (recommended)")
    print()


def example_2_ai_server_comparison():
    """Example 2: Compare AI server performance"""
    print("="*70)
    print("Example 2: AI Server Performance Comparison")
    print("="*70)
    
    # Initialize all AI servers
    ai_servers = {
        'AI1-IsolationForest': AIServer1(),
        'AI2-LOF': AIServer2(),
        'AI3-Statistical': AIServer3()
    }
    
    simulator = NetworkMetricsSimulator()
    
    # Train all servers
    print("\nTraining AI servers...")
    training_data = [simulator.generate_metrics() for _ in range(100)]
    for name, server in ai_servers.items():
        server.train(training_data)
        print(f"   {name} trained")
    
    # Test scenarios
    scenarios = {
        'Normal Traffic': lambda: simulator.generate_metrics(),
        'Link Failure': lambda: (simulator.inject_anomaly('link_failure'), simulator.generate_metrics())[1],
        'DDoS Attack': lambda: (simulator.inject_anomaly('ddos_attack'), simulator.generate_metrics())[1],
        'Congestion': lambda: (simulator.inject_anomaly('congestion'), simulator.generate_metrics())[1]
    }
    
    print("\nTesting scenarios (20 runs each)...\n")
    
    results = defaultdict(lambda: defaultdict(list))
    
    for scenario_name, scenario_func in scenarios.items():
        print(f"Testing: {scenario_name}")
        
        for _ in range(20):
            simulator.clear_anomaly()  # Reset
            metrics = scenario_func()
            
            for server_name, server in ai_servers.items():
                decision = server.propose_decision(metrics)
                results[scenario_name][server_name].append(decision["decision"])
        
        # Print results for this scenario
        print(f"  Results:")
        for server_name in ai_servers.keys():
            decisions = results[scenario_name][server_name]
            decision_counts = Counter(decisions)
            most_common = decision_counts.most_common(1)[0]
            print(f"    {server_name:25s}: {most_common[0]:10s} ({most_common[1]/20*100:.0f}%)")
        print()
    
    simulator.clear_anomaly()


def example_3_advanced_anomaly_scenarios():
    """Example 3: Advanced anomaly detection scenarios"""
    print("="*70)
    print("Example 3: Advanced Anomaly Scenarios")
    print("="*70)
    
    sra = StructuredRandomnessAlgorithm(cs=0.45)
    ai_servers = [AIServer1(), AIServer2(), AIServer3()]
    simulator = NetworkMetricsSimulator()
    executor = DecisionExecutor(use_sdn=False)
    analyzer = PerformanceAnalyzer()
    
    # Train AI servers
    print("\nTraining AI servers (Parallel)...")
    training_data = [simulator.generate_metrics() for _ in range(100)]
    
    import concurrent.futures
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        futures = [executor.submit(ai.train, training_data) for ai in ai_servers]
        concurrent.futures.wait(futures)
        
    print("   Training complete\n")
    
    # Define complex scenario timeline
    scenarios = [
        (5, None, "Normal operation"),
        (3, "link_failure", "Link failure detected!"),
        (2, None, "Recovery period"),
        (4, "ddos_attack", "DDoS attack in progress!"),
        (2, None, "Attack mitigated"),
        (3, "congestion", "Network congestion"),
        (3, None, "Back to normal"),
    ]
    
    print("Running advanced scenario timeline...\n")
    iteration = 0
    
    for duration, anomaly, description in scenarios:
        print(f"\n{'='*70}")
        print(f"   {description}")
        print(f"{'='*70}\n")
        
        if anomaly:
            simulator.inject_anomaly(anomaly)
        else:
            simulator.clear_anomaly()
        
        for _ in range(duration):
            iteration += 1
            
            # Collect metrics
            metrics = simulator.generate_metrics()
            
            # Get AI decisions (Parallel)
            with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
                futures = {executor.submit(ai.propose_decision, metrics): ai for ai in ai_servers}
                ai_decisions = []
                for future in concurrent.futures.as_completed(futures):
                    ai_decisions.append(future.result())
            
            # Ensure order matches expectations if needed, or just list them (SRA is order-agnostic mostly)
            
            # Calculate entropy
            entropy = sra.calculate_entropy(metrics)
            
            # SRA decision
            final_decision, metadata = sra.make_decision(ai_decisions, entropy)
            
            # Record for analysis
            metadata['entropy'] = entropy
            metadata['ai_decisions'] = ai_decisions # Store full objects
            analyzer.record_decision(metadata)
            
            # Print status
            dec_strings = [d["decision"] for d in ai_decisions]
            print(f"[{iteration:3d}] Entropy: {entropy:.3f} | "
                  f"AI: {dec_strings} | "
                  f"SRA: {final_decision:10s} | "
                  f"Delay: {metadata['delay_ms']}ms")
            
            # Execute if needed
            if final_decision != "normal":
                result = executor.execute(final_decision, metadata)
                if result.get('success'):
                    print(f"      Action executed: {result.get('message', 'N/A')}")
            
            time.sleep(0.5)
    
    # Print performance analysis
    analyzer.print_report()
    
    # Show action history
    print("Action Execution History:")
    history = executor.get_history()
    for i, action in enumerate(history[-10:], 1):  # Last 10 actions
        print(f"  {i}. {action.get('timestamp', 'N/A')[:19]} - "
              f"{action.get('decision', 'unknown'):10s} - "
              f"Success: {action.get('success', False)}")
    print()


def example_4_parameter_optimization():
    """Example 4: Find optimal Cs parameter"""
    print("="*70)
    print("Example 4: Cs Parameter Optimization")
    print("="*70)
    
    print("\nFinding optimal Cs for different network conditions...\n")
    
    # Test range of Cs values
    cs_range = [i/10 for i in range(0, 11, 2)]  # 0.0, 0.2, 0.4, 0.6, 0.8, 1.0
    
    scenarios = ['normal', 'link_failure', 'ddos_attack']
    
    results = {}
    
    for scenario in scenarios:
        print(f"\nTesting scenario: {scenario}")
        results[scenario] = {}
        
        for cs in cs_range:
            simulator = NetworkMetricsSimulator()
            sra = StructuredRandomnessAlgorithm(cs=cs)
            ai_servers = [AIServer1(), AIServer2(), AIServer3()]
            
            # Quick training
            training_data = [simulator.generate_metrics() for _ in range(50)]
            for ai in ai_servers:
                ai.train(training_data)
            
            # Inject anomaly
            if scenario != 'normal':
                simulator.inject_anomaly(scenario)
            
            # Run simulation
            correct_decisions = 0
            total_decisions = 0
            
            for _ in range(20):
                metrics = simulator.generate_metrics()
                ai_decisions = [ai.propose_decision(metrics) for ai in ai_servers]
                final_decision, metadata = sra.make_decision(ai_decisions, 0.5)
                
                # Check if decision makes sense for scenario
                if scenario == 'normal' and final_decision == 'normal':
                    correct_decisions += 1
                elif scenario != 'normal' and final_decision != 'normal':
                    correct_decisions += 1
                
                total_decisions += 1
            
            accuracy = correct_decisions / total_decisions if total_decisions > 0 else 0
            results[scenario][cs] = accuracy
            print(f"  Cs={cs:.1f}: {accuracy*100:.1f}% accuracy")
    
    # Find optimal Cs per scenario
    print("\nRecommended Cs values:")
    for scenario, cs_results in results.items():
        optimal_cs = max(cs_results.items(), key=lambda x: x[1])
        print(f"  {scenario:20s}: Cs = {optimal_cs[0]:.1f} ({optimal_cs[1]*100:.1f}% accuracy)")
    print()


def example_5_gns3_integration_demo():
    """Example 5: GNS3 Integration Demo"""
    print("="*70)
    print("Example 5: GNS3 Integration Demo")
    print("="*70)
    
    if not GNS3_CONFIG['enabled']:
        print("\nGNS3 integration is disabled in config.py")
        print("\nTo enable:")
        print("  1. Install GNS3 server")
        print("  2. Create Delta_Airport_Network project")
        print("  3. Set GNS3_CONFIG['enabled'] = True in src/config.py")
        print("  4. Update server_url if needed\n")
        return
    
    # Try to connect to GNS3
    try:
        from gns3_client import GNS3Client
        
        print("\nConnecting to GNS3 server...")
        client = GNS3Client()
        
        if client.connect():
            print("   Connected to GNS3!")
            
            # Discover topology
            print("\nDiscovering network topology...")
            topology = client.discover_topology()
            
            print(f"  Nodes: {len(topology['nodes'])}")
            print(f"  Links: {len(topology['links'])}")
            
            # List nodes
            if topology['nodes']:
                print("\n  Network Devices:")
                for node_id, node in list(topology['nodes'].items())[:5]:  # First 5
                    print(f"    - {node.get('name', 'Unknown')} "
                          f"({node.get('node_type', 'unknown')} - "
                          f"{node.get('status', 'unknown')})")
            
            print("\n   GNS3 integration working!")
        else:
            print("  Could not connect to GNS3 server")
            print("  Check that GNS3 is running and accessible")
    
    except Exception as e:
        print(f"\n  GNS3 integration error: {e}")
        print("  Make sure GNS3 server is installed and running")
    
    print()


def example_6_stress_test():
    """Example 6: Stress test with high-frequency decisions"""
    print("="*70)
    print("Example 6: High-Frequency Stress Test")
    print("="*70)
    
    print("\nRunning high-frequency simulation (100 decisions in rapid succession)...")
    print("   This tests the system's ability to handle rapid decision-making.\n")
    
    sra = StructuredRandomnessAlgorithm(cs=0.45)
    ai_servers = [AIServer1(), AIServer2(), AIServer3()]
    simulator = NetworkMetricsSimulator()
    executor = DecisionExecutor(use_sdn=False)
    
    # Quick training (Parallel)
    training_data = [simulator.generate_metrics() for _ in range(50)]
    import concurrent.futures
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        futures = [executor.submit(ai.train, training_data) for ai in ai_servers]
        concurrent.futures.wait(futures)
    
    start_time = time.time()
    decisions_made = 0
    actions_executed = 0
    
    # Inject various anomalies randomly
    anomaly_types = ['link_failure', 'ddos_attack', 'congestion', None]
    
    for i in range(100):
        # Randomly inject anomalies
        if i % 20 == 0:
            import random
            anomaly = random.choice(anomaly_types)
            if anomaly:
                simulator.inject_anomaly(anomaly)
            else:
                simulator.clear_anomaly()
        
        metrics = simulator.generate_metrics()
        
        # AI prediction (Parallel)
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
            futures = {executor.submit(ai.propose_decision, metrics): ai for ai in ai_servers}
            ai_decisions = [f.result() for f in concurrent.futures.as_completed(futures)]
        entropy = sra.calculate_entropy(metrics)
        final_decision, metadata = sra.make_decision(ai_decisions, entropy)
        
        decisions_made += 1
        
        if final_decision != "normal":
            executor.execute(final_decision, metadata)
            actions_executed += 1
        
        if (i + 1) % 20 == 0:
            print(f"  Progress: {i + 1}/100 decisions made...")
    
    elapsed_time = time.time() - start_time
    
    print(f"\nStress test complete!")
    print(f"\nPerformance Metrics:")
    print(f"  Total Decisions: {decisions_made}")
    print(f"  Actions Executed: {actions_executed}")
    print(f"  Elapsed Time: {elapsed_time:.2f} seconds")
    print(f"  Decisions/Second: {decisions_made/elapsed_time:.2f}")
    print(f"  Average Decision Time: {elapsed_time/decisions_made*1000:.2f} ms")
    print()


def example_7_targeted_actions():
    """Example 7: Targeted Network Actions"""
    print("="*70)
    print("Example 7: Targeted Network Actions")
    print("="*70)
    
    print("\nDemonstrating ability to target specific nodes (e.g., blocking an IP)...\n")
    
    sra = StructuredRandomnessAlgorithm(cs=0.0) # Deterministic for demo
    ai_server = AIServer1()
    simulator = NetworkMetricsSimulator()
    executor = DecisionExecutor(use_sdn=False)
    
    # Train
    training_data = [simulator.generate_metrics() for _ in range(50)]
    ai_server.train(training_data)
    
    # Create a metric with specific culprit details
    metrics = simulator.generate_metrics()
    metrics["latency"] = 200.0
    metrics["details"] = [
        {"name": "Router1", "ip": "192.168.1.1", "latency": 20.0},
        {"name": "AttackerPC", "ip": "10.0.0.55", "latency": 500.0}, # Culprit
        {"name": "Switch1", "ip": "192.168.1.10", "latency": 10.0}
    ]
    
    print("1. Metrics collected with high latency on 10.0.0.55")
    
    # AI Decision
    decision = ai_server.propose_decision(metrics)
    print(f"2. AI Proposed: {decision['decision']} on target {decision['metadata'].get('target')}")
    
    # SRA Decision
    final_decision, metadata = sra.make_decision([decision], entropy=0.5)
    print(f"3. SRA Finalized: {final_decision} with target {metadata.get('target')}")
    
    # Execution
    result = executor.execute(final_decision, metadata)
    print(f"4. Executor Result: {result.get('message')}")
    
    if "10.0.0.55" in str(result):
        print("\nSUCCESS: Targeted action applied correctly!")
    else:
        print("\nFAILURE: Target not found in execution result.")
    print()


def example_8_distributed_cluster():
    """Example 8: Distributed AI Cluster Demo"""
    print("="*70)
    print("Example 8: Distributed AI Cluster Demo")
    print("="*70)
    
    if not AI_CLUSTER_CONFIG["enabled"]:
        print("\nDistributed AI Cluster is disabled in config.py")
        print("To enable, set AI_CLUSTER_CONFIG['enabled'] = True")
        print("and ensure Docker containers are running.")
        return

    print("\nConnecting to Distributed AI Cluster...")
    from ai_cluster import AIClusterClient
    client = AIClusterClient()
    
    metrics = {"latency": 50.0, "packet_loss": 0.0, "bandwidth": 80.0, "connection_count": 100}
    
    try:
        decisions = client.get_decisions(metrics)
        print(f"Received {len(decisions)} decisions from cluster:")
        for i, d in enumerate(decisions, 1):
            print(f"  Node {i}: {d}")
        print("\nCluster communication successful!")
    except Exception as e:
        print(f"\nCluster communication failed: {e}")
        print("Ensure Docker containers are running: docker-compose up")
    print()


def main():
    """Run all advanced examples"""
    examples = [
        ("SRA Parameter Analysis", example_1_sra_parameter_analysis),
        ("AI Server Comparison", example_2_ai_server_comparison),
        ("Advanced Scenarios", example_3_advanced_anomaly_scenarios),
        ("Parameter Optimization", example_4_parameter_optimization),
        ("GNS3 Integration Demo", example_5_gns3_integration_demo),
        ("Stress Test / Benchmark", example_6_stress_test),
        ("Targeted Actions Demo", example_7_targeted_actions),
        ("Distributed Cluster Demo", example_8_distributed_cluster),
    ]
    
    print("\n")
    print("╔" + "="*68 + "╗")
    print("║" + " "*10 + "Delta Project - Advanced Examples" + " "*24 + "║")
    print("╚" + "="*68 + "╝")
    print("\nDemonstrating advanced capabilities of the Delta Project\n")
    
    # Interactive mode
    print("Select examples to run:")
    for i, (name, _) in enumerate(examples, 1):
        print(f"  {i}. {name}")
    print(f"  {len(examples) + 1}. Run all examples")
    print("  0. Exit")
    
    try:
        choice = input("\nEnter choice (0-8): ").strip()
        
        if choice == '0':
            print("Exiting...")
            return
        elif choice == str(len(examples) + 1):
            # Run all
            selected = examples
        else:
            idx = int(choice) - 1
            if 0 <= idx < len(examples):
                selected = [examples[idx]]
            else:
                print("Invalid choice!")
                return
    except (ValueError, KeyboardInterrupt):
        print("\nExiting...")
        return
    
    # Run selected examples
    for name, func in selected:
        try:
            print("\n")
            func()
            time.sleep(2)
        except KeyboardInterrupt:
            print("\n\nInterrupted by user.")
            break
        except Exception as e:
            print(f"\nError in {name}: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "="*70)
    print("   All selected examples completed!")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
