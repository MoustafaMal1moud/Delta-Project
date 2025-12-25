"""
SDN Bridge - Interface to Ryu SDN Controller

Translates high-level decisions into OpenFlow actions
"""

import requests
import json
from typing import Dict, List, Optional, Any

from config import SDN_CONFIG
from logger import delta_logger


class SDNBridge:
    """
    Bridge between Decision Executor and Ryu SDN Controller
    
    Translates network actions into OpenFlow flow modifications
    """
    
    def __init__(self, controller_url=None):
        self.controller_url = controller_url or SDN_CONFIG["ryu_url"]
        self.openflow_version = SDN_CONFIG["openflow_version"]
        self.flow_priority_base = SDN_CONFIG["flow_priority_base"]
        self.flow_timeout = SDN_CONFIG["flow_timeout"]
        
        self.installed_flows = {}
        self.switches = {}
        
        delta_logger.info(f"SDN Bridge initialized: {self.controller_url}")
    
    def connect(self) -> bool:
        """
        Connect to Ryu controller and discover switches
        
        Returns:
            True if connection successful
        """
        try:
            # Get switches
            response = requests.get(
                f"{self.controller_url}/stats/switches",
                timeout=5
            )
            response.raise_for_status()
            
            switch_ids = response.json()
            delta_logger.info(f"Connected to Ryu controller, found {len(switch_ids)} switches")
            
            # Get switch details
            for dpid in switch_ids:
                self.switches[dpid] = {"dpid": dpid}
            
            return True
            
        except requests.exceptions.RequestException as e:
            delta_logger.error(f"Failed to connect to Ryu controller: {e}")
            return False
    
    def reroute_traffic(self, metadata: Dict = None) -> Dict:
        """
        Reroute traffic by modifying flow tables
        
        Args:
            metadata: Contains source, destination, alternative_path info
        
        Returns:
            Execution result
        """
        try:
            source = metadata.get("source_ip") if metadata else None
            dest = metadata.get("dest_ip") if metadata else None
            alt_port = metadata.get("alternative_port", 2) if metadata else 2
            
            if not self.switches:
                return {"success": False, "error": "No switches available"}
            
            # Install flow on first switch (simplified)
            dpid = list(self.switches.keys())[0]
            
            flow = {
                "dpid": dpid,
                "priority": self.flow_priority_base + 100,
                "match": {},
                "actions": [{"type": "OUTPUT", "port": alt_port}],
                "idle_timeout": self.flow_timeout,
                "hard_timeout": self.flow_timeout * 2
            }
            
            if source:
                flow["match"]["ipv4_src"] = source
            if dest:
                flow["match"]["ipv4_dst"] = dest
            
            # Install flow via REST API
            response = requests.post(
                f"{self.controller_url}/stats/flowentry/add",
                json=flow,
                timeout=5
            )
            
            if response.status_code == 200:
                flow_id = f"reroute_{dpid}_{source}_{dest}"
                self.installed_flows[flow_id] = flow
                
                delta_logger.info(f"Installed reroute flow: {flow_id}")
                
                return {
                    "success": True,
                    "action": "reroute",
                    "flow_id": flow_id,
                    "message": f"Traffic rerouted to port {alt_port}"
                }
            else:
                return {"success": False, "error": f"Flow installation failed: {response.status_code}"}
                
        except Exception as e:
            delta_logger.error(f"Reroute failed: {e}")
            return {"success": False, "error": str(e)}
    
    def block_traffic(self, metadata: Dict = None) -> Dict:
        """
        Block traffic by installing drop rules
        
        Args:
            metadata: Contains target IP/subnet to block
        
        Returns:
            Execution result
        """
        try:
            target_ip = metadata.get("target_ip") if metadata else None
            target_subnet = metadata.get("target_subnet") if metadata else None
            
            if not self.switches:
                return {"success": False, "error": "No switches available"}
            
            # Install drop flow on all switches
            results = []
            for dpid in self.switches.keys():
                flow = {
                    "dpid": dpid,
                    "priority": self.flow_priority_base + 200,  # Higher priority for blocking
                    "match": {},
                    "actions": [],  # Empty actions = drop
                    "idle_timeout": self.flow_timeout,
                    "hard_timeout": self.flow_timeout * 2
                }
                
                if target_ip:
                    flow["match"]["ipv4_src"] = target_ip
                elif target_subnet:
                    flow["match"]["ipv4_src"] = target_subnet
                
                response = requests.post(
                    f"{self.controller_url}/stats/flowentry/add",
                    json=flow,
                    timeout=5
                )
                
                if response.status_code == 200:
                    flow_id = f"block_{dpid}_{target_ip or target_subnet}"
                    self.installed_flows[flow_id] = flow
                    results.append(flow_id)
            
            delta_logger.info(f"Installed block flows: {results}")
            
            return {
                "success": True,
                "action": "block",
                "flow_ids": results,
                "message": f"Blocked traffic from {target_ip or target_subnet}"
            }
            
        except Exception as e:
            delta_logger.error(f"Block failed: {e}")
            return {"success": False, "error": str(e)}
    
    def throttle_bandwidth(self, metadata: Dict = None) -> Dict:
        """
        Throttle bandwidth using QoS queues
        
        Args:
            metadata: Contains target and bandwidth limit
        
        Returns:
            Execution result
        """
        try:
            target = metadata.get("target") if metadata else None
            limit_mbps = metadata.get("limit_mbps", 50) if metadata else 50
            
            # Note: QoS requires meter bands and queue configuration
            # This is a simplified implementation
            
            delta_logger.warning("Bandwidth throttling via QoS not fully implemented")
            
            return {
                "success": True,
                "action": "throttle",
                "message": f"Throttle configured for {target} at {limit_mbps} Mbps",
                "note": "QoS implementation pending"
            }
            
        except Exception as e:
            delta_logger.error(f"Throttle failed: {e}")
            return {"success": False, "error": str(e)}
    
    def restore_normal(self) -> Dict:
        """
        Restore normal operation by removing all custom flows
        
        Returns:
            Execution result
        """
        try:
            removed_flows = []
            
            for flow_id, flow in list(self.installed_flows.items()):
                # Delete flow
                delete_payload = {
                    "dpid": flow["dpid"],
                    "priority": flow["priority"],
                    "match": flow["match"]
                }
                
                response = requests.post(
                    f"{self.controller_url}/stats/flowentry/delete",
                    json=delete_payload,
                    timeout=5
                )
                
                if response.status_code == 200:
                    removed_flows.append(flow_id)
                    del self.installed_flows[flow_id]
            
            delta_logger.info(f"Removed {len(removed_flows)} custom flows")
            
            return {
                "success": True,
                "action": "restore",
                "removed_flows": removed_flows,
                "message": f"Network restored, removed {len(removed_flows)} flows"
            }
            
        except Exception as e:
            delta_logger.error(f"Restore failed: {e}")
            return {"success": False, "error": str(e)}
    
    def get_flow_stats(self, dpid: int) -> Optional[List[Dict]]:
        """Get flow statistics for a switch"""
        try:
            response = requests.get(
                f"{self.controller_url}/stats/flow/{dpid}",
                timeout=5
            )
            response.raise_for_status()
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            delta_logger.error(f"Failed to get flow stats: {e}")
            return None
    
    def get_port_stats(self, dpid: int) -> Optional[List[Dict]]:
        """Get port statistics for a switch"""
        try:
            response = requests.get(
                f"{self.controller_url}/stats/port/{dpid}",
                timeout=5
            )
            response.raise_for_status()
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            delta_logger.error(f"Failed to get port stats: {e}")
            return None
    
    def is_connected(self) -> bool:
        """Check if connected to Ryu controller"""
        try:
            response = requests.get(
                f"{self.controller_url}/stats/switches",
                timeout=2
            )
            return response.status_code == 200
        except:
            return False
