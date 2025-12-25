# Delta Project - AI-Driven Self-Healing Network Simulation

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

## Overview

The **Delta Project** is an AI-driven self-healing network simulation framework that uses the novel **Structured Randomness Algorithm (SRA)** to manage and self-heal network infrastructures in real-time.

### Key Features

- **🧠 AI-Driven Decision Making**: 3 independent AI servers using different anomaly detection approaches
- **🎲 Structured Randomness Algorithm**: Novel decision-making framework blending deterministic and stochastic processes
- **🌐 GNS3 Integration**: Real network simulation with topology discovery and control
- **🔀 SDN Controller Support**: OpenFlow-based network action execution via Ryu
- **🔧 Self-Healing**: Automatic detection and remediation of network issues
- **📊 REST API**: Complete API for monitoring and control
- **📈 Real-time Monitoring**: Continuous metrics collection and analysis

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Delta Main Server                      │
│                                                             │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐          │
│  │ AI Server 1 │  │ AI Server 2 │  │ AI Server 3 │          │
│  │ (Isolation  │  │    (LOF)    │  │(Statistical)│          │
│  │   Forest)   │  │             │  │             │          │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘          │
│         │                │                │                 │
│         └────────────────┼────────────────┘                 │
│                          │                                  │
│                  ┌───────▼────────┐                         │
│                  │  SRA Algorithm │                         │
│                  │   (Napoleon)   │                         │
│                  └───────┬────────┘                         │
│                          │                                  │
│                  ┌───────▼────────┐                         │
│                  │    Decision    │                         │
│                  │    Executor    │                         │
│                  └───────┬────────┘                         │
│                          │                                  │
│         ┌────────────────┴────────────────┐                 │
│         │                                 │                 │
│  ┌──────▼──────┐                  ┌───────▼───────┐         │
│  │ GNS3 Network│                  │ SDN Controller│         │
│  │  Simulation │                  │     (Ryu)     │         │
│  └─────────────┘                  └───────────────┘         │
└─────────────────────────────────────────────────────────────┘
```

## Documentation

📚 **[Comprehensive Project Manual](docs/reference/project_manual.md)**

### Advanced Documentation

- 🏗️ **[System Architecture](docs/reference/ARCHITECTURE.md)** - Diagrams, components, and data flow.
- 🔌 **[API Reference](docs/reference/API_REFERENCE.md)** - Complete REST API specification.
- 📐 **[Algorithm Specification](docs/reference/SRA_SPECIFICATION.md)** - Mathematical theory behind SRA.
- 🧪 **[Evaluation Report](evaluation_report.md)** - Final project validation results.

### Setup & Guides

- [GNS3 Topology Setup](docs/guides/topology_setup.md)
- [Local GNS3 Connection](docs/guides/local_gns3_connection.md)
- [Custom Server Setup](docs/guides/custom_server_setup.md)
- [SDN Controller Guide](docs/guides/ryu_controller_guide.md)
- [Implementation Walkthrough](walkthrough.md)

## Quick Start

### Prerequisites

- Python 3.8+ (Python 3.12 supported)
- pip package manager

### Installation

1. **Clone the repository**

   ```bash
   git clone <repository-url>
   cd SRA
   ```

2. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

   _Note: Includes `os-ken`, a Python 3.12 compatible fork of Ryu._

3. **Run the Advanced Example**

   ```bash
   python examples/example_usage.py
   ```

   This runs a full simulation without needing GNS3 or SDN setup.

4. **Start the Main Server**
   ```bash
   python src/main_server.py
   ```

## Configuration

Edit `src/config.py` to enable GNS3 and SDN integration:

```python
# For GNS3 integration
GNS3_CONFIG = {"enabled": True, "server_url": "http://localhost:3080", ...}

# For SDN control
SDN_CONFIG = {"enabled": True, "ryu_url": "http://localhost:8080", ...}
```

### Basic Usage

**Check server health:**

```bash
curl http://localhost:5000/health
```

**Get server status:**

```bash
curl http://localhost:5000/status
```

**Get current network metrics:**

```bash
curl http://localhost:5000/metrics
```

**Simulate a network failure:**

```bash
curl -X POST http://localhost:5000/simulate/failure
```

**Simulate a DDoS attack:**

```bash
curl -X POST http://localhost:5000/simulate/attack
```

**Get recent decisions:**

```bash
curl http://localhost:5000/decisions?count=10
```

## Components

### 1. SRA Algorithm (`sra_core.py`)

The Structured Randomness Algorithm (SRA), also known as the Napoleon Algorithm, combines:

- **Cs (Structured Randomness Coefficient)**: Controls balance between deterministic and random behavior (0.0 = fully deterministic, 1.0 = fully random)
- **Random Weighting**: Assigns random weights to AI server decisions
- **Temporal Delays**: Randomized execution delays prevent pattern prediction
- **Perturbation**: Controlled random noise to final decisions
- **Entropy Calculation**: Measures network chaos level

### 2. AI Servers (`ai_server.py`)

Three independent AI servers, each using a different anomaly detection approach:

- **AI Server 1**: Isolation Forest (unsupervised learning)
- **AI Server 2**: Local Outlier Factor (density-based detection)
- **AI Server 3**: Statistical thresholds (z-score based)

Each server proposes decisions: `normal`, `reroute`, `block`, or `throttle`

### 3. Network Monitor (`network_monitor.py`)

Collects network metrics:

- Latency (ms)
- Bandwidth (Mbps)
- Packet loss (%)
- Connection count

Supports both simulated metrics and real metrics from GNS3.

### 4. Decision Executor (`decision_executor.py`)

Executes network actions:

- **Reroute**: Change traffic paths
- **Block**: Block suspicious traffic/subnets
- **Throttle**: Apply bandwidth limitations
- **Restore**: Return to normal operation

### 5. GNS3 Client (`gns3_client.py`)

Integrates with GNS3 for:

- Topology discovery
- Node/link status monitoring
- Device control
- Real-time metrics collection

### 6. SDN Bridge (`sdn_bridge.py`)

Connects to Ryu SDN controller for:

- OpenFlow flow table management
- Traffic rerouting via flow modifications
- Access control via drop rules
- QoS enforcement

## GNS3 Integration

See [`docs/topology_setup.md`](docs/topology_setup.md) for detailed instructions on setting up the topology.

**NEW:** See [`docs/local_gns3_connection.md`](docs/local_gns3_connection.md) for a step-by-step guide to connecting your local GNS3 server.

Key topics:

- Setting up the airport network topology
- Configuring OpenFlow switches
- Installing Ryu SDN controller
- Testing scenarios

## API Reference

### Health & Status

- `GET /health` - Health check
- `GET /status` - Server status and statistics
- `GET /metrics` - Latest network metrics
- `GET /decisions?count=N` - Recent decisions

### Simulation

- `POST /simulate/failure` - Simulate link failure
- `POST /simulate/attack` - Simulate DDoS attack
- `POST /simulate/congestion` - Simulate congestion
- `POST /clear_anomaly` - Clear active anomaly

### GNS3 Integration

- `GET /gns3/topology` - Get network topology from GNS3

### SDN Integration

- `GET /sdn/flows` - Get OpenFlow statistics

## Configuration

Key configuration files:

- **`src/config.py`**: Main configuration (SRA, AI, network, GNS3, SDN)
- **`requirements.txt`**: Python dependencies
- **`docs/topology_setup.md`**: GNS3 topology guide

### Important Settings

**SRA Configuration:**

```python
SRA_CONFIG = {
    "cs": 0.45,  # Balance between deterministic/random
    "delay_min_ms": 500,  # Minimum decision delay
    "delay_max_ms": 2000,  # Maximum decision delay
}
```

**AI Configuration:**

```python
AI_CONFIG = {
    "training_window": 100,  # Training samples
    "decision_threshold": 0.7,  # Anomaly threshold
}
```

## Project Structure

```
SRA/
├── src/
│   ├── main_server.py         # Main server orchestrator
│   ├── sra_core.py            # SRA algorithm implementation
│   ├── ai_server.py           # AI servers (3x)
│   ├── network_monitor.py     # Metrics collection
│   ├── decision_executor.py   # Action execution
│   ├── gns3_client.py         # GNS3 API client
│   ├── gns3_metrics.py        # GNS3 metrics collector
│   ├── sdn_bridge.py          # SDN controller bridge
│   ├── config.py              # Configuration
│   └── logger.py              # Logging system
├── docs/
│   └── topology_setup.md      # GNS3 setup guide
├── tests/                     # Unit tests
├── examples/                  # Example scripts
├── logs/                      # Log files
├── requirements.txt           # Dependencies
└── README.md                  # This file
```

## Use Cases

### 1. Link Failure Self-Healing

- AI detects high latency and packet loss
- SRA decides to reroute traffic
- SDN controller modifies flow tables
- Traffic flows through backup path

### 2. DDoS Attack Mitigation

- AI detects abnormal connection spike
- SRA decides to block suspicious subnet
- SDN installs drop rules
- Attack traffic is blocked

### 3. Network Congestion Management

- AI detects high latency with low bandwidth
- SRA decides to throttle low-priority traffic
- SDN applies QoS policies
- Critical services maintain performance

## Testing

Run unit tests:

```bash
pytest tests/
```

Run with coverage:

```bash
pytest --cov=src tests/
```

## Logging

Logs are stored in the `logs/` directory:

- `system.log` - General system logs
- `metrics.log` - Network metrics (JSON format)
- `decisions.log` - SRA decisions and actions (JSON format)

## Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License.

## References

1. Delta Project Documentation
2. Structured Randomness Algorithm (SRA) Paper
3. GNS3 Documentation: https://docs.gns3.com/
4. Ryu SDN Framework: https://ryu-sdn.org/

## Contact

For questions and support, please open an issue on GitHub.

---

**Delta Project** - Building the future of self-healing networks with AI and structured randomness.
