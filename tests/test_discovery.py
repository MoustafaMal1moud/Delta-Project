"""
Unit tests for Enhanced Network Discovery and Monitoring
"""

import pytest
import sys
import os
from unittest.mock import MagicMock, patch

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from gns3_client import GNS3Client
from gns3_metrics import GNS3MetricsCollector

class TestDiscovery:
    
    @pytest.fixture
    def mock_node(self):
        return {
            "node_id": "node-1",
            "name": "Router-1",
            "node_type": "dynamips",
            "category": "router",
            "status": "started",
            "properties": {
                "ip_address": "192.168.1.1"
            }
        }
    
    def test_node_type_detection(self, mock_node):
        """Test automatic node type detection"""
        client = GNS3Client()
        
        # Router
        assert client._determine_node_type(mock_node) == "router"
        
        # Switch
        mock_node["name"] = "Switch-1"
        mock_node["category"] = "switch"
        assert client._determine_node_type(mock_node) == "switch"
        
        # Server
        mock_node["name"] = "Ubuntu-Server"
        mock_node["category"] = "guest"
        mock_node["node_type"] = "docker"
        assert client._determine_node_type(mock_node) == "server"
        
        # End Device
        mock_node["name"] = "PC-1"
        mock_node["node_type"] = "vpcs"
        assert client._determine_node_type(mock_node) == "end_device"
    
    def test_ip_extraction(self, mock_node):
        """Test IP address extraction"""
        client = GNS3Client()
        
        # From properties
        assert client._extract_ip_address(mock_node) == "192.168.1.1"
        
        # From console (aux)
        mock_node["properties"] = {}
        mock_node["console_type"] = "telnet_aux"
        mock_node["console"] = 5001
        assert client._extract_ip_address(mock_node) == "127.0.0.1:5001"
        
        # None
        mock_node["console_type"] = "vnc"
        assert client._extract_ip_address(mock_node) is None

    @patch('subprocess.run')
    def test_real_ping(self, mock_run, mock_node):
        """Test real ping execution"""
        collector = GNS3MetricsCollector()
        
        # Mock successful ping
        mock_run.return_value = MagicMock(returncode=0)
        
        latency = collector._ping_node(mock_node)
        assert latency is not None
        assert latency >= 0
        
        # Verify command called
        mock_run.assert_called_once()
        args = mock_run.call_args[0][0]
        assert "ping" in args[0]
        assert "192.168.1.1" in args
        
        # Mock failed ping
        mock_run.return_value = MagicMock(returncode=1)
        latency = collector._ping_node(mock_node)
        assert latency is None
