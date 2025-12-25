"""
Decision Execution Layer

Executes network actions based on SRA decisions
Supports both simulated execution and real SDN controller integration
"""

from typing import Dict, Any
from datetime import datetime
from collections import defaultdict

from config import DECISION_CONFIG, SDN_CONFIG
from logger import delta_logger


class DecisionExecutor:
    """
    Executes network management decisions
    
    Actions:
    - normal: No action needed
    - reroute: Change traffic paths
    - block: Block suspicious subnet/traffic
    - throttle: Apply bandwidth limits
    - restore: Remove restrictions and return to normal
    """
    
    def __init__(self, use_sdn=False):
        self.use_sdn = use_sdn and SDN_CONFIG["enabled"]
        self.action_history = []
        self.last_action_time = defaultdict(float)
        self.active_actions = {}  # Track currently active actions
        
        if self.use_sdn:
            from sdn_bridge import SDNBridge
            self.sdn = SDNBridge()
            delta_logger.info("Decision executor initialized with SDN controller")
        else:
            self.sdn = None
            delta_logger.info("Decision executor initialized in simulation mode")
    
    def execute(self, decision: str, metadata: Dict = None) -> Dict[str, Any]:
        """
        Execute a decision
        
        Args:
            decision: Decision type ('normal', 'reroute', 'block', 'throttle', 'restore')
            metadata: Additional context about the decision
        
        Returns:
            Execution result dictionary
        """
        if decision not in DECISION_CONFIG["actions"]:
            delta_logger.error(f"Unknown decision: {decision}")
            return {"success": False, "error": "Unknown decision type"}
        
        # Check cooldown
        if not self._check_cooldown(decision):
            delta_logger.debug(f"Decision {decision} is in cooldown period")
            return {"success": False, "error": "Action in cooldown"}
        
        # Execute based on decision type
        if decision == "normal":
            result = self._execute_normal()
        elif decision == "reroute":
            result = self._execute_reroute(metadata)
        elif decision == "block":
            result = self._execute_block(metadata)
        elif decision == "throttle":
            result = self._execute_throttle(metadata)
        elif decision == "restore":
            result = self._execute_restore(metadata)
        else:
            result = {"success": False, "error": "Unimplemented decision"}
        
        # Log execution
        result.update({
            "decision": decision,
            "timestamp": datetime.now().isoformat(),
            "metadata": metadata
        })
        
        self.action_history.append(result)
        self._update_cooldown(decision)
        
        delta_logger.log_action(decision, metadata.get("target", "network") if metadata else "network", result)
        delta_logger.info(f"Executed decision: {decision} - Success: {result.get('success', False)}")
        
        return result
    
    def _execute_normal(self) -> Dict:
        """Normal operation - no action needed"""
        return {
            "success": True,
            "action": "normal",
            "message": "Network operating normally"
        }
    
    def _execute_reroute(self, metadata: Dict = None) -> Dict:
        """
        Reroute traffic through alternative path
        
        In simulation: logs the action
        With SDN: modifies flow tables
        """
        if self.sdn:
            return self.sdn.reroute_traffic(metadata)
        
        # Simulation mode
        target = metadata.get("target", "default_path") if metadata else "default_path"
        alternative_path = metadata.get("alternative", "backup_path") if metadata else "backup_path"
        
        self.active_actions["reroute"] = {
            "target": target,
            "alternative": alternative_path,
            "action": "reroute"
        }
        
        return {
            "success": True,
            "action": "reroute",
            "message": f"Traffic rerouted from {target} to {alternative_path}",
            "simulated": True
        }
    
    def _execute_block(self, metadata: Dict = None) -> Dict:
        """
        Block suspicious traffic or subnet
        
        In simulation: logs the action
        With SDN: installs drop rules
        """
        if self.sdn:
            return self.sdn.block_traffic(metadata)
        
        # Simulation mode
        target = metadata.get("target", "suspicious_subnet") if metadata else "suspicious_subnet"
        
        self.active_actions["block"] = {
            "target": target,
            "action": "block"
        }
        
        return {
            "success": True,
            "action": "block",
            "message": f"Blocked traffic from/to {target}",
            "simulated": True
        }
    
    def _execute_throttle(self, metadata: Dict = None) -> Dict:
        """
        Throttle bandwidth for low-priority traffic
        
        In simulation: logs the action
        With SDN: applies QoS policies
        """
        if self.sdn:
            return self.sdn.throttle_bandwidth(metadata)
        
        # Simulation mode
        target = metadata.get("target", "low_priority_traffic") if metadata else "low_priority_traffic"
        bandwidth_limit = metadata.get("limit_mbps", 50) if metadata else 50
        
        self.active_actions["throttle"] = {
            "target": target,
            "limit_mbps": bandwidth_limit,
            "action": "throttle"
        }
        
        return {
            "success": True,
            "action": "throttle",
            "message": f"Throttled {target} to {bandwidth_limit} Mbps",
            "simulated": True
        }
    
    def _execute_restore(self, metadata: Dict = None) -> Dict:
        """
        Restore network to normal operation
        
        Removes all custom rules and restrictions
        """
        if self.sdn:
            return self.sdn.restore_normal()
        
        # Simulation mode
        cleared_actions = list(self.active_actions.keys())
        self.active_actions.clear()
        
        return {
            "success": True,
            "action": "restore",
            "message": f"Network restored to normal operation (cleared: {cleared_actions})",
            "cleared_actions": cleared_actions,
            "simulated": True
        }
    
    def _check_cooldown(self, decision: str) -> bool:
        """Check if action is in cooldown period"""
        cooldown = DECISION_CONFIG["action_cooldown_sec"]
        last_time = self.last_action_time.get(decision, 0)
        current_time = datetime.now().timestamp()
        
        return (current_time - last_time) >= cooldown
    
    def _update_cooldown(self, decision: str):
        """Update last action time"""
        self.last_action_time[decision] = datetime.now().timestamp()
    
    def get_active_actions(self) -> Dict:
        """Get currently active actions"""
        return self.active_actions.copy()
    
    def get_history(self, count=None) -> list:
        """Get action execution history"""
        if count is None:
            return self.action_history.copy()
        return self.action_history[-count:]
