"""
GNS3 API Client

Integrates with GNS3 server to:
- Discover network topology
- Monitor device status
- Collect real-time metrics
- Execute network actions
"""

import requests
import json
from typing import Dict, List, Optional, Any
from config import GNS3_CONFIG
from logger import delta_logger


class GNS3Client:
    """
    Client for GNS3 REST API
    
    API Documentation: https://gns3-server.readthedocs.io/
    """
    
    def __init__(self, server_url=None):
        self.server_url = server_url or GNS3_CONFIG["server_url"]
        self.api_version = GNS3_CONFIG["api_version"]
        self.base_url = f"{self.server_url}/{self.api_version}"
        self.timeout = GNS3_CONFIG["timeout"]
        self.project_name = GNS3_CONFIG["project_name"]
        
        self.project_id = None
        self.nodes = {}
        self.links = {}
        
        delta_logger.info(f"GNS3 Client initialized: {self.server_url}")
    
    def connect(self) -> bool:
        """
        Connect to GNS3 server and validate connection
        
        Returns:
            True if connection successful
        """
        try:
            response = requests.get(
                f"{self.base_url}/version",
                timeout=self.timeout
            )
            response.raise_for_status()
            
            version_info = response.json()
            delta_logger.info(f"Connected to GNS3 server version: {version_info.get('version', 'unknown')}")
            
            # Try to find/create project
            self._get_or_create_project()
            
            return True
            
        except requests.exceptions.RequestException as e:
            delta_logger.error(f"Failed to connect to GNS3 server: {e}")
            return False
    
    def _get_or_create_project(self):
        """Get existing project or create new one"""
        try:
            # List all projects
            response = requests.get(
                f"{self.base_url}/projects",
                timeout=self.timeout
            )
            response.raise_for_status()
            
            projects = response.json()
            
            # Find project by name
            for project in projects:
                if project.get("name") == self.project_name:
                    self.project_id = project["project_id"]
                    delta_logger.info(f"Found existing project: {self.project_name} ({self.project_id})")
                    return
            
            # Create new project if not found
            response = requests.post(
                f"{self.base_url}/projects",
                json={"name": self.project_name},
                timeout=self.timeout
            )
            response.raise_for_status()
            
            project = response.json()
            self.project_id = project["project_id"]
            delta_logger.info(f"Created new project: {self.project_name} ({self.project_id})")
            
        except requests.exceptions.RequestException as e:
            delta_logger.error(f"Failed to get/create project: {e}")
    
    def discover_topology(self) -> Dict:
        """
        Discover network topology
        
        Returns:
            Dictionary with nodes and links
        """
        if not self.project_id:
            delta_logger.error("No project ID available")
            return {"nodes": {}, "links": {}}
        
        try:
            # Get nodes
            response = requests.get(
                f"{self.base_url}/projects/{self.project_id}/nodes",
                timeout=self.timeout
            )
            response.raise_for_status()
            nodes = response.json()
            
            # Get links
            response = requests.get(
                f"{self.base_url}/projects/{self.project_id}/links",
                timeout=self.timeout
            )
            response.raise_for_status()
            links = response.json()
            
            # Store topology
            self.nodes = {node["node_id"]: node for node in nodes}
            self.links = {link["link_id"]: link for link in links}
            
            # Enhance node information
            for node_id, node in self.nodes.items():
                node["type"] = self._determine_node_type(node)
                node["ip_address"] = self._extract_ip_address(node)
                node["status_detail"] = node.get("status", "unknown")
            
            delta_logger.info(f"Discovered topology: {len(self.nodes)} nodes, {len(self.links)} links")
            
            return {
                "nodes": self.nodes,
                "links": self.links
            }
            
        except requests.exceptions.RequestException as e:
            delta_logger.error(f"Failed to discover topology: {e}")
            return {"nodes": {}, "links": {}}

    def _determine_node_type(self, node: Dict) -> str:
        """Determine node type based on properties"""
        name = node.get("name", "").lower()
        node_type = node.get("node_type", "").lower()
        category = node.get("category", "").lower()
        
        if "router" in name or "router" in category:
            return "router"
        elif "switch" in name or "switch" in category or "ethernet_switch" in node_type:
            return "switch"
        elif "server" in name or "docker" in node_type:
            return "server"
        elif "pc" in name or "vpcs" in node_type:
            return "end_device"
        return "unknown"

    def _extract_ip_address(self, node: Dict) -> Optional[str]:
        """Extract IP address from node properties"""
        # This depends on the specific node type and configuration
        # For VPCS/Docker, it might be in properties
        properties = node.get("properties", {})
        
        # Check for auxiliary console IP (often used for management)
        if "aux" in node.get("console_type", ""):
            return f"127.0.0.1:{node.get('console')}"
            
        # Check properties for common IP fields
        # Note: In GNS3, IPs are often configured inside the VM/container
        # and not visible in the API unless explicitly set in properties
        if "ip_address" in properties:
            return properties["ip_address"]
            
        return None
    
    def get_node_status(self, node_id: str) -> Optional[Dict]:
        """Get status of a specific node"""
        if not self.project_id:
            return None
        
        try:
            response = requests.get(
                f"{self.base_url}/projects/{self.project_id}/nodes/{node_id}",
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            delta_logger.error(f"Failed to get node status: {e}")
            return None
    
    def get_link_status(self, link_id: str) -> Optional[Dict]:
        """Get status of a specific link"""
        if not self.project_id:
            return None
        
        try:
            response = requests.get(
                f"{self.base_url}/projects/{self.project_id}/links/{link_id}",
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            delta_logger.error(f"Failed to get link status: {e}")
            return None
    
    def start_node(self, node_id: str) -> bool:
        """Start a node"""
        if not self.project_id:
            return False
        
        try:
            response = requests.post(
                f"{self.base_url}/projects/{self.project_id}/nodes/{node_id}/start",
                timeout=self.timeout
            )
            response.raise_for_status()
            delta_logger.info(f"Started node: {node_id}")
            return True
            
        except requests.exceptions.RequestException as e:
            delta_logger.error(f"Failed to start node: {e}")
            return False
    
    def stop_node(self, node_id: str) -> bool:
        """Stop a node"""
        if not self.project_id:
            return False
        
        try:
            response = requests.post(
                f"{self.base_url}/projects/{self.project_id}/nodes/{node_id}/stop",
                timeout=self.timeout
            )
            response.raise_for_status()
            delta_logger.info(f"Stopped node: {node_id}")
            return True
            
        except requests.exceptions.RequestException as e:
            delta_logger.error(f"Failed to stop node: {e}")
            return False
    
    def get_compute_resources(self) -> Optional[Dict]:
        """Get compute resource information"""
        try:
            response = requests.get(
                f"{self.base_url}/computes",
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            delta_logger.error(f"Failed to get compute resources: {e}")
            return None
    
    def execute_command(self, node_id: str, command: str) -> Optional[str]:
        """
        Execute command on a node via console
        
        Note: This requires additional setup for console access
        """
        delta_logger.warning("Console command execution not yet fully implemented")
        return None
    
    def get_all_nodes(self) -> List[Dict]:
        """Get list of all nodes in the project"""
        return list(self.nodes.values())
    
    def get_all_links(self) -> List[Dict]:
        """Get list of all links in the project"""
        return list(self.links.values())
    
    def is_connected(self) -> bool:
        """Check if connected to GNS3 server"""
        try:
            response = requests.get(
                f"{self.base_url}/version",
                timeout=2
            )
            return response.status_code == 200
        except:
            return False
