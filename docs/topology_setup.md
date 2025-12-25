# GNS3 Topology Setup Guide

## Overview

This guide explains how to set up the Airport Network topology in GNS3 for testing the Delta Project.

## Network Architecture

### Topology Overview

```
┌─────────────────────────────────────────────────────────┐
│                    Airport Network                      │
│                                                         │
│  ┌──────────────┐         ┌──────────────┐              │
│  │  Core Router │◄───────►│  Core Router │              │
│  │      R1      │         │      R2      │              │
│  └───────┬──────┘         └──────┬───────┘              │
│          │                       │                      │
│  ┌───────▼─────────────────────► │                      │
│  │                               │                      │
│  │  Distribution Layer Switches  │                      │
│  │                               │                      │
│  ├─────────┬──────────┬──────────┤                      │
│  │         │          │          │                      │
│  ▼         ▼          ▼          ▼                      │
│ SW1       SW2        SW3        SW-DMZ                  │
│ Term-A    Term-B     Term-C     (Public)                │
│  │         │          │          │                      │
│  ▼         ▼          ▼          ▼                      │
│ Access    Access     Access     Web                     │
│ Devices   Devices    Devices    Servers                 │
│                                                         │
│  Out-of-Band Management Network                         │
│  ┌───────────────────────────────────────┐              │
│  │  AI-Server-1  AI-Server-2  AI-Server-3│              │
│  └───────────────────────────────────────┘              │
└─────────────────────────────────────────────────────────┘
```

## Device Requirements

### Core Layer

- **2x Core Routers** (Cisco IOSv or equivalent)
  - Purpose: Redundant core routing
  - Required features: OSPF, HSRP/VRRP
  - Minimum specs: 2 CPUs, 2GB RAM

### Distribution Layer

- **4x Distribution Switches**
  - 3x for terminals (Term-A, B, C)
  - 1x for DMZ
  - Required features: Layer 3 switching, VLANs
  - **At least 1 switch must support OpenFlow for SDN integration**

### Access Layer

- **Multiple access devices** (as needed)
  - CCTV cameras (simulated)
  - Gate systems
  - Staff PCs
  - Guest WiFi access points

### Management Network

- **3x AI Servers** (Docker containers or Linux VMs)
  - Run Delta Project Python code
  - Out-of-band management connection
  - Minimum specs: 1 CPU, 1GB RAM each

## IP Addressing Scheme

### Core Network

- Core Network: `10.0.0.0/24`
  - R1: `10.0.0.1`
  - R2: `10.0.0.2`

### Distribution Layer

- Terminal A: `10.1.0.0/16`
- Terminal B: `10.2.0.0/16`
- Terminal C: `10.3.0.0/16`
- DMZ: `192.168.100.0/24`

### Management Network (Out-of-Band)

- Management: `172.16.0.0/24`
  - AI-Server-1: `172.16.0.101`
  - AI-Server-2: `172.16.0.102`
  - AI-Server-3: `172.16.0.103`
  - GNS3 Server: `172.16.0.1`

## VLAN Configuration

| VLAN ID | Name       | Purpose                | Subnet           |
| ------- | ---------- | ---------------------- | ---------------- |
| 10      | Terminal-A | Terminal A devices     | 10.1.0.0/16      |
| 20      | Terminal-B | Terminal B devices     | 10.2.0.0/16      |
| 30      | Terminal-C | Terminal C devices     | 10.3.0.0/16      |
| 100     | DMZ        | Public services        | 192.168.100.0/24 |
| 999     | Management | AI servers, monitoring | 172.16.0.0/24    |

## OpenFlow Switch Configuration

At least one switch needs to be configured for OpenFlow to enable SDN control.

### Option 1: Open vSwitch

1. Add Open vSwitch device in GNS3
2. Configure OpenFlow 1.3:

```bash
ovs-vsctl set-controller br0 tcp:172.16.0.1:6633
ovs-vsctl set bridge br0 protocols=OpenFlow13
```

### Option 2: Hardware/Virtual Switch with OpenFlow Support

Configure to connect to Ryu controller at `tcp:172.16.0.1:6633`

## Router Configuration Example

### Core Router R1 (Cisco IOS)

```cisco
!
hostname R1-Core
!
interface GigabitEthernet0/0
 description Link to R2
 ip address 10.0.0.1 255.255.255.0
 no shutdown
!
interface GigabitEthernet0/1
 description Link to Distribution Layer
 ip address 10.10.0.1 255.255.255.0
 no shutdown
!
router ospf 1
 network 10.0.0.0 0.0.0.255 area 0
 network 10.10.0.0 0.0.0.255 area 0
!
```

## AI Server Setup

### Install Required Software

On each AI server (Linux VM or Docker):

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and dependencies
sudo apt install python3 python3-pip git -y

# Clone Delta Project
cd /opt
git clone <your-repo> delta-project
cd delta-project

# Install dependencies
pip3 install -r requirements.txt

# Configure server
# Edit src/config.py to enable GNS3 and SDN
```

### Configure GNS3 Connection

Edit `src/config.py`:

```python
GNS3_CONFIG = {
    "enabled": True,
    "server_url": "http://172.16.0.1:3080",
    "project_name": "Delta_Airport_Network",
    # ...
}
```

### Configure SDN Controller

Edit `src/config.py`:

```python
SDN_CONFIG = {
    "enabled": True,
    "controller_type": "ryu",
    "ryu_url": "http://172.16.0.101:8080",
    # ...
}
```

## Ryu SDN Controller Setup

Install Ryu on AI-Server-1:

```bash
pip3 install ryu

# Start Ryu with REST API
ryu-manager --ofp-tcp-listen-port=6633 \
            --wsapi-port=8080 \
            ryu.app.ofctl_rest \
            ryu.app.simple_switch_13
```

## Testing the Setup

### 1. Verify GNS3 Connectivity

```bash
# From AI server
curl http://172.16.0.1:3080/v2/version
curl http://172.16.0.1:3080/v2/projects
```

### 2. Verify SDN Controller

```bash
# Check Ryu is running
curl http://172.16.0.101:8080/stats/switches

# Should return list of connected switches
```

### 3. Start Delta Server

```bash
cd /opt/delta-project
python3 src/main_server.py
```

### 4. Test API Endpoints

```bash
# Health check
curl http://localhost:5000/health

# Get status
curl http://localhost:5000/status

# Get topology from GNS3
curl http://localhost:5000/gns3/topology

# Simulate link failure
curl -X POST http://localhost:5000/simulate/failure
```

## Scenario Testing

### Scenario 1: Link Failure Recovery

1. Start all devices in GNS3
2. Verify normal operation
3. Simulate link failure:
   ```bash
   curl -X POST http://localhost:5000/simulate/failure
   ```
4. Observe AI servers detecting anomaly
5. Watch SRA make decision
6. Verify traffic reroutes through backup path

### Scenario 2: DDoS Attack Detection

1. Simulate DDoS attack:
   ```bash
   curl -X POST http://localhost:5000/simulate/attack
   ```
2. AI servers should detect high connection count
3. SRA should decide to block or throttle
4. Verify SDN flows are installed to mitigate attack

### Scenario 3: Network Congestion

1. Generate traffic using traffic generators
2. Monitor metrics via API
3. Observe throttling decisions
4. Verify QoS policies applied

## Troubleshooting

### GNS3 Connection Issues

- Verify GNS3 server is running
- Check firewall rules
- Verify IP connectivity from AI server to GNS3 server

### SDN Controller Issues

- Verify Ryu is running: `ps aux | grep ryu`
- Check OpenFlow connection: `ovs-vsctl show`
- Verify controller IP is reachable

### AI Server Issues

- Check logs: `tail -f logs/system.log`
- Verify dependencies: `pip3 list`
- Test API individually: `python3 -m pytest tests/`

## Next Steps

1. Expand topology with more terminals
2. Add security devices (firewalls, IDS)
3. Implement additional use cases
4. Create custom traffic patterns
5. Develop dashboard for visualization
