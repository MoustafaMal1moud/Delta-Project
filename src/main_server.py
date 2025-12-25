"""
Delta Project - Main Server

AI-Driven Self-Healing Network Simulation Framework
Integrates SRA algorithm, AI servers, and network monitoring
"""

import time
import threading
import requests
import signal
import sys
import atexit
from flask import Flask, jsonify, request
from typing import Dict, List, Optional

from config import SERVER_CONFIG, AI_CONFIG, NETWORK_CONFIG, DECISION_CONFIG, GNS3_CONFIG, SDN_CONFIG, AI_CLUSTER_CONFIG, DECISION_NORMAL
from logger import delta_logger
from sra_core import StructuredRandomnessAlgorithm as SRA
from ai_server import AIServer1, AIServer2, AIServer3
from network_monitor import MetricsCollector
from decision_executor import DecisionExecutor
from gns3_client import GNS3Client
from gns3_metrics import GNS3MetricsCollector
from sdn_bridge import SDNBridge

class ClusterClient:
    """Client for communicating with distributed AI cluster"""
    def __init__(self):
        self.nodes = AI_CLUSTER_CONFIG["nodes"]
        self.timeout = AI_CLUSTER_CONFIG["timeout"]
        self.leader_url = None
        
    def find_leader(self):
        """Find the current leader node"""
        for node_url in self.nodes:
            try:
                resp = requests.get(f"{node_url}/status", timeout=1)
                if resp.status_code == 200:
                    data = resp.json()
                    if data.get("role") == "LEADER":
                        self.leader_url = node_url
                        delta_logger.info(f"Found Cluster Leader: {node_url}")
                        return True
            except Exception as e:
                delta_logger.debug(f"Node {node_url} unreachable: {e}")
                continue
        return False
        
    def get_decision(self, metrics):
        """Get decision from cluster leader"""
        if not self.leader_url:
            if not self.find_leader():
                delta_logger.error("No leader found in cluster")
                return None
                
        try:
            resp = requests.post(f"{self.leader_url}/analyze", json=metrics, timeout=self.timeout)
            if resp.status_code == 200:
                return resp.json()
            elif resp.status_code == 400 and "Not leader" in resp.text:
                # Leader changed, retry discovery
                self.find_leader()
                return None
        except Exception as e:
            # Leader might be down
            delta_logger.warning(f"Leader {self.leader_url} unreachable: {e}, rediscovering...")
            self.leader_url = None
            self.find_leader()
            return None

class DeltaMainServer:
    def __init__(self, use_gns3=False, use_sdn=False):
        self.app = app
        self.sra = SRA()
        
        # AI Setup: Local or Distributed
        self.distributed_ai = AI_CLUSTER_CONFIG["enabled"]
        if self.distributed_ai:
            self.cluster_client = ClusterClient()
            self.ai_servers = [] # Not used in distributed mode
            delta_logger.info("Initialized in Distributed AI Cluster mode")
        else:
            self.cluster_client = None
            delta_logger.info("Initialized in Local AI mode")

        # Initialize AI servers
        self.ai_servers = [
            AIServer1(),
            AIServer2(),
            AIServer3()
        ]
        delta_logger.info(f"Initialized {len(self.ai_servers)} AI servers")
        
        # Initialize network monitoring
        self.metrics_collector = MetricsCollector(use_gns3=use_gns3)
        
        # Initialize decision executor
        self.decision_executor = DecisionExecutor(use_sdn=use_sdn)
        
        # Initialize GNS3 client if enabled
        self.gns3_client = None
        if use_gns3 and GNS3_CONFIG["enabled"]:
            self.gns3_client = GNS3Client()
            if self.gns3_client.connect():
                delta_logger.info("GNS3 integration enabled and connected")
                self.gns3_client.discover_topology()
            else:
                delta_logger.warning("GNS3 enabled but connection failed, using simulator")
                self.gns3_client = None
        
        # Initialize SDN bridge if enabled
        self.sdn_bridge = None
        if use_sdn and SDN_CONFIG["enabled"]:
            self.sdn_bridge = SDNBridge()
            if self.sdn_bridge.connect():
                delta_logger.info("SDN controller integration enabled and connected")
            else:
                delta_logger.warning("SDN enabled but connection failed")
                self.sdn_bridge = None
        
        # Server state
        self.running = False
        self.monitoring_thread = None
        self.status = {
            "state": "initialized",
            "decisions_count": 0,
            "anomalies_detected": 0,
            "actions_executed": 0
        }
        
        delta_logger.info("Delta Server initialization complete")
    
    def train_ai_servers(self, training_window=100):
        """
        Train AI servers with initial data
        
        Args:
            training_window: Number of samples to collect for training
        """
        delta_logger.info(f"Collecting {training_window} samples for AI training...")
        
        training_data = []
        for i in range(training_window):
            metrics = self.metrics_collector.collect_metrics()
            training_data.append(metrics)
            time.sleep(0.1)  # Small delay between samples
        
        # Train each AI server concurrently
        import concurrent.futures
        
        delta_logger.info("Starting parallel training of AI models...")
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
            futures = [
                executor.submit(ai_server.train, training_data) 
                for ai_server in self.ai_servers
            ]
            
            # Wait for all to complete
            concurrent.futures.wait(futures)
        
        delta_logger.info("AI servers training complete")
    
    def monitoring_loop(self):
        """
        Main monitoring and decision-making loop
        
        Continuously:
        1. Collect metrics
        2. Get AI decisions
        3. Apply SRA
        4. Execute decision
        """
        delta_logger.info("Starting monitoring loop")
        interval = SERVER_CONFIG["monitoring_loop_interval"]
        
        while self.running:
            try:
                # 1. Collect current metrics
                metrics = self.metrics_collector.collect_metrics()
                
                # 2. Get decisions
                ai_decisions = []
                
                if self.distributed_ai:
                    # Distributed Mode: Ask Cluster Leader
                    cluster_result = self.cluster_client.get_decision(metrics)
                    if cluster_result:
                        # Leader returns aggregated decision + votes
                        leader_decision = cluster_result.get("leader_decision", DECISION_NORMAL)
                        leader_metadata = cluster_result.get("metadata", {})
                        
                        # Simulate 3 decisions for SRA compatibility
                        votes = cluster_result.get("votes", [])
                        if votes:
                            # Use full decision objects if available
                            ai_decisions = votes
                            while len(ai_decisions) < 3:
                                ai_decisions.append({"decision": DECISION_NORMAL, "metadata": {}})
                        else:
                            # Fallback
                            ai_decisions = [{"decision": leader_decision, "metadata": leader_metadata}] * 3
                    else:
                        # Cluster unreachable
                        delta_logger.warning("AI Cluster unreachable, assuming normal")
                        ai_decisions = [{"decision": DECISION_NORMAL, "metadata": {}}] * 3
                else:
                    # Local Mode - Parallel Execution
                    # Use ThreadPoolExecutor to run AI predictions concurrently
                    import concurrent.futures
                    
                    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
                        # Submit all prediction tasks
                        future_to_ai = {
                            executor.submit(ai.propose_decision, metrics): ai 
                            for ai in self.ai_servers
                        }
                        
                        # Collect results as they complete
                        ai_decisions = []
                        for future in concurrent.futures.as_completed(future_to_ai):
                            try:
                                decision = future.result()
                                ai_decisions.append(decision)
                            except Exception as e:
                                delta_logger.error(f"AI Server prediction failed: {e}")
                                # Fallback for failed server
                                ai_decisions.append({"decision": DECISION_NORMAL, "metadata": {"error": str(e)}})
                                
                    # Ensure we have 3 decisions (even if some failed dramatically)
                    while len(ai_decisions) < 3:
                        ai_decisions.append({"decision": DECISION_NORMAL, "metadata": {"fallback": True}})
                
                # Count anomalies
                if any(d.get("decision") != DECISION_NORMAL for d in ai_decisions):
                    self.status["anomalies_detected"] += 1
                
                # 3. Calculate network entropy
                entropy = self.sra.calculate_entropy(metrics)
                
                # 4. Apply SRA to combine decisions
                final_decision, metadata = self.sra.make_decision(ai_decisions, entropy)
                self.status["decisions_count"] += 1
                
                # Log decision with full SRA metadata
                delta_logger.log_decision(
                    ai_decisions=[d.get("decision") for d in ai_decisions],
                    sra_weights=metadata.get("weights", []),
                    final_decision=final_decision,
                    entropy=entropy,
                    delay_ms=metadata.get("delay_ms", 0),
                    cs=metadata.get("cs"),
                    energy=metadata.get("energy"),
                    stability_bound=metadata.get("stability_bound")
                )
                
                # 5. Execute decision with delay
                if final_decision != DECISION_NORMAL and SERVER_CONFIG["enable_auto_healing"]:
                    delay_ms = metadata.get("delay_ms", 500)
                    
                    def execute_action():
                        result = self.decision_executor.execute(final_decision, metadata)
                        if result.get("success"):
                            self.status["actions_executed"] += 1
                    
                    # Execute with delay
                    if delay_ms > 0:
                        threading.Timer(delay_ms / 1000.0, execute_action).start()
                    else:
                        execute_action()
                
                # Wait for next iteration
                time.sleep(interval)
                
            except Exception as e:
                delta_logger.error(f"Error in monitoring loop: {e}")
                time.sleep(interval)
        
        delta_logger.info("Monitoring loop stopped")
    
    def start(self):
        """Start the Delta server"""
        if self.running:
            delta_logger.warning("Server already running")
            return
        
        delta_logger.info("Starting Delta Server...")
        
        # Load pre-trained models
        for ai in self.ai_servers:
            ai.load_model()
            
        # If still not trained, use lightweight training (fallback)
        if not all(ai.is_trained for ai in self.ai_servers):
            delta_logger.warning("Models not pretrained. Starting lightweight training...")
            self.train_ai_servers(AI_CONFIG["training_window"])
        
        # Start monitoring loop in background thread
        self.running = True
        self.status["state"] = "running"
        self.monitoring_thread = threading.Thread(target=self.monitoring_loop, daemon=True)
        self.monitoring_thread.start()
        
        delta_logger.info("Delta Server started successfully")
    
    def stop(self):
        """Stop the Delta server"""
        delta_logger.info("Stopping Delta Server...")
        
        self.running = False
        self.status["state"] = "stopped"
        
        if self.monitoring_thread:
            self.monitoring_thread.join(timeout=5)
        
        delta_logger.info("Delta Server stopped")
    
    def get_status(self) -> Dict:
        """Get current server status"""
        status = self.status.copy()
        status["latest_metrics"] = self.metrics_collector.get_latest()
        status["active_actions"] = self.decision_executor.get_active_actions()
        status["ai_servers_trained"] = all(ai.is_trained for ai in self.ai_servers)
        status["gns3_connected"] = self.gns3_client.is_connected() if self.gns3_client else False
        status["sdn_connected"] = self.sdn_bridge.is_connected() if self.sdn_bridge else False
        
        return status


# Flask API
app = Flask(__name__)
delta_server = None


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "Delta Project Server",
        "version": "1.0.0"
    })


@app.route('/status', methods=['GET'])
def get_status():
    """Get server status"""
    if delta_server:
        return jsonify(delta_server.get_status())
    return jsonify({"error": "Server not initialized"}), 500


@app.route('/metrics', methods=['GET'])
def get_metrics():
    """Get latest network metrics"""
    if delta_server:
        metrics = delta_server.metrics_collector.get_latest()
        return jsonify(metrics)
    return jsonify({"error": "Server not initialized"}), 500


@app.route('/decisions', methods=['GET'])
def get_decisions():
    """Get recent decisions"""
    if delta_server:
        count = request.args.get('count', 10, type=int)
        decisions = delta_server.decision_executor.get_history(count)
        return jsonify({"decisions": decisions, "count": len(decisions)})
    return jsonify({"error": "Server not initialized"}), 500


@app.route('/simulate/failure', methods=['POST'])
def simulate_failure():
    """Simulate a network link failure"""
    if delta_server:
        delta_server.metrics_collector.inject_anomaly("link_failure")
        return jsonify({"message": "Link failure simulated"})
    return jsonify({"error": "Server not initialized"}), 500


@app.route('/simulate/attack', methods=['POST'])
def simulate_attack():
    """Simulate a DDoS attack"""
    if delta_server:
        delta_server.metrics_collector.inject_anomaly("ddos_attack")
        return jsonify({"message": "DDoS attack simulated"})
    return jsonify({"error": "Server not initialized"}), 500


@app.route('/simulate/congestion', methods=['POST'])
def simulate_congestion():
    """Simulate network congestion"""
    if delta_server:
        delta_server.metrics_collector.inject_anomaly("congestion")
        return jsonify({"message": "Network congestion simulated"})
    return jsonify({"error": "Server not initialized"}), 500


@app.route('/clear_anomaly', methods=['POST'])
def clear_anomaly():
    """Clear active anomaly"""
    if delta_server:
        delta_server.metrics_collector.clear_anomaly()
        return jsonify({"message": "Anomaly cleared"})
    return jsonify({"error": "Server not initialized"}), 500


@app.route('/performance', methods=['GET'])
def get_performance():
    """Get SRA performance metrics (KPIs from Delta documentation)"""
    if delta_server:
        metrics = delta_server.sra.get_metrics()
        return jsonify(metrics)
    return jsonify({"error": "Server not initialized"}), 500


@app.route('/gns3/topology', methods=['GET'])
def get_gns3_topology():
    """Get GNS3 network topology"""
    if delta_server and delta_server.gns3_client:
        topology = delta_server.gns3_client.discover_topology()
        return jsonify(topology)
    return jsonify({"error": "GNS3 not available"}), 400


@app.route('/sdn/flows', methods=['GET'])
def get_sdn_flows():
    """Get SDN flow stats"""
    if delta_server and delta_server.sdn_bridge:
        # Get flows from all switches
        flows = {}
        for dpid in delta_server.sdn_bridge.switches.keys():
            flows[dpid] = delta_server.sdn_bridge.get_flow_stats(dpid)
        return jsonify(flows)
    return jsonify({"error": "SDN controller not available"}), 400


@app.route('/network/scan', methods=['POST'])
def scan_network():
    """Trigger full network discovery"""
    if delta_server and delta_server.gns3_client:
        topology = delta_server.gns3_client.discover_topology()
        return jsonify({
            "message": "Network scan complete",
            "nodes_count": len(topology.get("nodes", {})),
            "links_count": len(topology.get("links", {})),
            "topology": topology
        })
    return jsonify({"error": "GNS3 not available"}), 400


@app.route('/network/traffic', methods=['GET'])
def get_network_traffic():
    """Get detailed network traffic stats"""
    if delta_server:
        metrics = delta_server.metrics_collector.collect_metrics()
        
        # Enhance with per-node details if available
        detailed_stats = {
            "summary": metrics,
            "nodes": []
        }
        
        if delta_server.gns3_client:
            nodes = delta_server.gns3_client.get_all_nodes()
            for node in nodes:
                node_stats = {
                    "name": node.get("name"),
                    "type": node.get("type", "unknown"),
                    "ip": node.get("ip_address"),
                    "status": node.get("status")
                }
                detailed_stats["nodes"].append(node_stats)
                
        return jsonify(detailed_stats)
    return jsonify({"error": "Server not initialized"}), 500


def main():
    """Main entry point"""
    global delta_server
    
    # Check if GNS3 and SDN should be enabled
    use_gns3 = GNS3_CONFIG["enabled"]
    use_sdn = SDN_CONFIG["enabled"]
    
    delta_logger.info(f"Starting with GNS3={'enabled' if use_gns3 else 'disabled'}, SDN={'enabled' if use_sdn else 'disabled'}")
    
    # Initialize Delta server
    delta_server = DeltaMainServer(use_gns3=use_gns3, use_sdn=use_sdn)
    
    # Start the server
    delta_server.start()
    
    # Start Flask API
    delta_logger.info(f"Starting Flask API on {SERVER_CONFIG['host']}:{SERVER_CONFIG['port']}")
    app.run(
        host=SERVER_CONFIG["host"],
        port=SERVER_CONFIG["port"],
        debug=SERVER_CONFIG["debug"]
    )


def signal_handler(signum, frame):
    """Handle shutdown signals gracefully"""
    delta_logger.info(f"Received signal {signum}, initiating graceful shutdown...")
    global delta_server
    if delta_server:
        delta_server.stop()
    sys.exit(0)


def cleanup():
    """Cleanup on normal exit"""
    global delta_server
    if delta_server:
        delta_logger.info("Performing cleanup...")
        delta_server.stop()


if __name__ == "__main__":
    # Register signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    atexit.register(cleanup)
    
    try:
        main()
    except Exception as e:
        delta_logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)
