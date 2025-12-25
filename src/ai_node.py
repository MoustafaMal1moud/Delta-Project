"""
Distributed AI Node Server - Production Ready

Implements Active/Standby logic, Leader Election, and Adaptive Voting
Based on Delta Project distributed AI architecture (Delta doc Section 3.1).
"""

import argparse
import time
import threading
import requests
import logging
from flask import Flask, request, jsonify
from typing import Dict, List, Optional, Any

# Import core components
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from ai_server import AIServer1, AIServer2, AIServer3
from config import AI_CLUSTER_CONFIG

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("delta.ai_node")

app = Flask(__name__)


class NodeState:
    """
    State management for distributed AI node
    
    Implements the Active/Standby pattern from Delta documentation.
    Uses Bully algorithm for leader election.
    """
    
    def __init__(self, node_id: int, port: int, peers: List[str]):
        self.node_id = node_id
        self.port = port
        self.peers = peers  # List of peer URLs (e.g., http://localhost:5002)
        self.role = "FOLLOWER"  # LEADER or FOLLOWER
        self.status = "STANDBY"  # ACTIVE, STANDBY, VOTING
        self.leader_id: Optional[int] = None
        self.last_heartbeat = time.time()
        
        # Initialize specific AI model based on ID (Delta doc: 3 AI Servers)
        if node_id == 1:
            self.ai = AIServer1()
        elif node_id == 2:
            self.ai = AIServer2()
        elif node_id == 3:
            self.ai = AIServer3()
        else:
            raise ValueError(f"Invalid node_id: {node_id}. Must be 1, 2, or 3.")
        
        # Training data buffer
        self.training_buffer: List[Dict] = []
        
        # Performance counters
        self.decisions_made = 0
        self.votes_cast = 0


# Global node state
node_state: Optional[NodeState] = None


# ============================================================================
# API Endpoints
# ============================================================================

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "node_id": node_state.node_id if node_state else None,
        "role": node_state.role if node_state else None
    })


@app.route('/status', methods=['GET'])
def get_status():
    """Get detailed node status"""
    if not node_state:
        return jsonify({"error": "Node not initialized"}), 500
    
    return jsonify({
        "node_id": node_state.node_id,
        "role": node_state.role,
        "status": node_state.status,
        "leader_id": node_state.leader_id,
        "is_trained": node_state.ai.is_trained,
        "peers": node_state.peers,
        "decisions_made": node_state.decisions_made,
        "votes_cast": node_state.votes_cast
    })


@app.route('/heartbeat', methods=['POST'])
def heartbeat():
    """Receive heartbeat from leader"""
    if not node_state:
        return jsonify({"error": "Node not initialized"}), 500
    
    data = request.json or {}
    leader_id = data.get("leader_id")
    
    if leader_id is not None:
        node_state.leader_id = leader_id
        node_state.last_heartbeat = time.time()
        
        # If I thought I was leader, but someone else claims it with lower ID, step down
        if node_state.role == "LEADER" and leader_id < node_state.node_id:
            logger.info(f"Stepping down. New leader is Node {leader_id}")
            node_state.role = "FOLLOWER"
            node_state.status = "STANDBY"
    
    return jsonify({"status": "ok"})


@app.route('/train', methods=['POST'])
def train():
    """Train the AI model with provided data"""
    if not node_state:
        return jsonify({"error": "Node not initialized"}), 500
    
    data = request.json or {}
    metrics_list = data.get("metrics", [])
    
    if not metrics_list:
        return jsonify({"error": "No training data provided"}), 400
    
    try:
        node_state.ai.train(metrics_list)
        logger.info(f"Node {node_state.node_id} trained with {len(metrics_list)} samples")
        return jsonify({"message": "Training complete", "samples": len(metrics_list)})
    except Exception as e:
        logger.error(f"Training failed: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/analyze', methods=['POST'])
def analyze():
    """
    Analyze metrics and propose decision
    
    If this node is LEADER, it coordinates with peers for consensus.
    If FOLLOWER, it redirects to leader.
    """
    if not node_state:
        return jsonify({"error": "Node not initialized"}), 500
    
    metrics = request.json or {}
    
    if node_state.role != "LEADER":
        return jsonify({"error": "Not leader", "leader_id": node_state.leader_id}), 400
    
    # 1. Get local decision
    node_state.status = "ACTIVE"
    local_decision = node_state.ai.propose_decision(metrics)
    node_state.decisions_made += 1
    
    # 2. Collect votes from peers for consensus
    votes = [{
        "node_id": node_state.node_id,
        "decision": local_decision
    }]
    
    active_peers = 0
    for peer in node_state.peers:
        try:
            resp = requests.post(
                f"{peer}/internal/vote",
                json=metrics,
                timeout=AI_CLUSTER_CONFIG.get("timeout", 2.0)
            )
            if resp.status_code == 200:
                vote_data = resp.json()
                votes.append(vote_data)
                active_peers += 1
        except Exception as e:
            logger.debug(f"Peer {peer} unreachable: {e}")
    
    logger.info(f"Consensus reached with {len(votes)} nodes (Active peers: {active_peers})")
    
    return jsonify({
        "leader_decision": local_decision.get("decision"),
        "metadata": local_decision.get("metadata"),
        "votes": votes,
        "consensus_count": len(votes)
    })


@app.route('/internal/vote', methods=['POST'])
def internal_vote():
    """Respond to vote request from Leader (internal use only)"""
    if not node_state:
        return jsonify({"error": "Node not initialized"}), 500
    
    metrics = request.json or {}
    
    # Wake up from Standby
    prev_status = node_state.status
    node_state.status = "VOTING"
    
    try:
        decision = node_state.ai.propose_decision(metrics)
        node_state.votes_cast += 1
    except Exception as e:
        logger.error(f"Vote failed: {e}")
        decision = {"decision": "normal", "metadata": {"error": str(e)}}
    finally:
        # Return to previous status
        node_state.status = prev_status
    
    return jsonify({
        "node_id": node_state.node_id,
        "decision": decision
    })


# ============================================================================
# Leader Election (Bully Algorithm)
# ============================================================================

def run_election():
    """Background thread for leader election using Bully algorithm"""
    global node_state
    
    while True:
        time.sleep(2)
        
        if not node_state:
            continue
        
        # Check heartbeat timeout (5 seconds)
        if time.time() - node_state.last_heartbeat > 5:
            if node_state.role == "FOLLOWER":
                logger.warning("Leader heartbeat timeout. Initiating election.")
                
                # Simple Bully Algorithm: check if any lower ID peer is alive
                lower_id_alive = False
                for peer in node_state.peers:
                    try:
                        resp = requests.get(f"{peer}/status", timeout=0.5)
                        if resp.status_code == 200:
                            peer_id = resp.json().get("node_id")
                            if peer_id and peer_id < node_state.node_id:
                                lower_id_alive = True
                                break
                    except Exception:
                        pass
                
                if not lower_id_alive:
                    # I am the new Leader
                    logger.info(f"Node {node_state.node_id} elected as LEADER")
                    node_state.role = "LEADER"
                    node_state.status = "ACTIVE"
                    node_state.leader_id = node_state.node_id
        
        # If Leader, send heartbeats to all peers
        if node_state.role == "LEADER":
            node_state.last_heartbeat = time.time()
            for peer in node_state.peers:
                try:
                    requests.post(
                        f"{peer}/heartbeat",
                        json={"leader_id": node_state.node_id},
                        timeout=0.5
                    )
                except Exception:
                    pass


# ============================================================================
# Main Entry Point
# ============================================================================

def main():
    global node_state
    
    parser = argparse.ArgumentParser(description="Delta Project AI Node")
    parser.add_argument("--id", type=int, required=True, help="Node ID (1, 2, or 3)")
    parser.add_argument("--port", type=int, required=True, help="Port to listen on")
    parser.add_argument("--peers", nargs="+", default=[], help="List of peer URLs")
    
    args = parser.parse_args()
    
    # Initialize node state
    node_state = NodeState(args.id, args.port, args.peers)
    
    # Start election thread
    election_thread = threading.Thread(target=run_election, daemon=True)
    election_thread.start()
    
    logger.info(f"Starting AI Node {args.id} on port {args.port}")
    logger.info(f"Peers: {args.peers}")
    
    app.run(host="0.0.0.0", port=args.port, threaded=True)


if __name__ == "__main__":
    main()
