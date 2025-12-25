# Delta Project - Comprehensive Manual

**Version:** 1.0.0  
**Status:** Core Implementation Complete  
**Date:** December 2025

---

## 1. Project Overview

The **Delta Project** is an AI-driven self-healing network simulation framework. It uses a novel decision-making engine called the **Structured Randomness Algorithm (SRA)** to manage network stability, security, and performance.

### Key Capabilities

- **Self-Healing**: Automatically detects and fixes network anomalies (Link failures, DDoS, Congestion).
- **AI-Driven**: Uses 3 independent AI models to propose decisions.
- **Structured Randomness**: Blends deterministic logic with controlled randomness to avoid predictable patterns.
- **Real-World Integration**: Connects to GNS3 for network simulation and Ryu/os-ken for SDN control.

---

## 2. System Architecture

The system is composed of 6 main modules working in harmony:

```mermaid
graph TD
    subgraph "Decision Layer"
        AI[AI Servers (3x)] --> SRA[SRA Algorithm]
        SRA --> DE[Decision Executor]
    end

    subgraph "Monitoring Layer"
        NM[Network Monitor] --> AI
        NM --> SRA
    end

    subgraph "Infrastructure Layer"
        GNS3[GNS3 Network] --> NM
        DE --> SDN[SDN Controller]
        SDN --> GNS3
    end
```

### 2.1 Core Components

| Component             | File                       | Description                                                                                            |
| --------------------- | -------------------------- | ------------------------------------------------------------------------------------------------------ |
| **SRA Core**          | `src/sra_core.py`          | The "brain" of the system. Calculates entropy and combines AI decisions using the Napoleon algorithm.  |
| **AI Servers**        | `src/ai_server.py`         | Three anomaly detection models: Isolation Forest, Local Outlier Factor (LOF), and Statistical Z-Score. |
| **Network Monitor**   | `src/network_monitor.py`   | Collects metrics (latency, bandwidth, packet loss). Supports both Simulation and GNS3 modes.           |
| **Decision Executor** | `src/decision_executor.py` | Executes actions: `reroute`, `block`, `throttle`, `restore`.                                           |
| **Main Server**       | `src/main_server.py`       | Flask-based orchestrator that runs the monitoring loop and exposes a REST API.                         |

---

## 3. Installation & Setup

### 3.1 Prerequisites

- Python 3.8+ (Python 3.12 recommended)
- GNS3 (optional, for real simulation)
- Ryu/os-ken (optional, for SDN control)

### 3.2 Installation Steps

1. **Clone the Repository**

   ```bash
   git clone <repo_url>
   cd SRA
   ```

2. **Install Dependencies**

   ```bash
   pip install -r requirements.txt
   ```

   _Note: We use `os-ken` instead of `ryu` for Python 3.12 compatibility._

3. **Install GNS3 Server (Optional)**
   ```bash
   pip install gns3-server
   ```

---

## 4. Usage Guide

### 4.1 Running Examples (Simulation Mode)

The easiest way to test the system is using the advanced example script. It runs entirely in simulation mode, requiring no external tools.

```bash
python examples/example_usage.py
```

**Options:**

1. **SRA Parameter Analysis**: See how `Cs` affects decisions.
2. **AI Server Comparison**: Test different AI models against anomalies.
3. **Advanced Scenarios**: Run a full "movie-like" timeline of failures and attacks.
4. **Stress Test**: Benchmark the system performance.

### 4.2 Running the Main Server

Start the REST API server to interact with external systems.

```bash
python src/main_server.py
```

The server runs on `http://localhost:5000`.

### 4.3 Configuration

Edit `src/config.py` to toggle modes:

```python
# Enable GNS3 Integration
GNS3_CONFIG["enabled"] = True

# Enable SDN Control
SDN_CONFIG["enabled"] = True
```

---

## 5. Integration Guide

### 5.1 GNS3 Integration

Connects Delta Project to a real GNS3 topology.

- **Guide**: [docs/topology_setup.md](topology_setup.md)
- **Key File**: `src/gns3_client.py`
- **Function**: Discovers nodes/links and collects real-time metrics.

### 5.2 SDN Controller (Ryu/os-ken)

Controls OpenFlow switches to execute network actions.

- **Guide**: [docs/ryu_controller_guide.md](ryu_controller_guide.md)
- **Key File**: `src/sdn_bridge.py`
- **Command**:
  ```bash
  ryu-manager --ofp-tcp-listen-port=6633 --wsapi-port=8080 ryu.app.ofctl_rest ryu.app.simple_switch_13
  ```

---

## 6. API Reference

The Main Server exposes a REST API for monitoring and control.

### Monitoring

- `GET /status`: System health and stats.
- `GET /metrics`: Current network metrics.
- `GET /decisions`: History of recent decisions.

### Simulation Control

- `POST /simulate/failure`: Trigger a link failure.
- `POST /simulate/attack`: Trigger a DDoS attack.
- `POST /simulate/congestion`: Trigger network congestion.
- `POST /clear_anomaly`: Restore normal metrics.

### External Info

- `GET /gns3/topology`: Get current GNS3 topology.
- `GET /sdn/flows`: Get active OpenFlow rules.

---

## 7. Troubleshooting

| Issue                     | Solution                                                                    |
| ------------------------- | --------------------------------------------------------------------------- |
| **`ryu` install fails**   | Use `pip install os-ken` instead. It's the modern fork.                     |
| **GNS3 connection error** | Ensure GNS3 server is running and `server_url` in `config.py` is correct.   |
| **AI decisions disagree** | This is normal! The SRA algorithm resolves conflicts using weighted voting. |
| **High latency**          | Check `SERVER_CONFIG["monitoring_loop_interval"]`. Default is 5s.           |

---

## 8. Future Roadmap

- [ ] **Phase 8**: Complete GNS3 Topology Setup (Manual).
- [ ] **Phase 9**: Web Dashboard (Frontend).
- [ ] **Phase 10**: Reinforcement Learning for adaptive weights.
