# Quick Start Guide: Running Delta Project with GNS3 Locally

This guide provides a simple, direct path to integrate, setup, and run the Delta Project with a local GNS3 installation.

## 1. Prerequisites

- **OS**: Windows (already installed)
- **Python**: Python 3.8 or higher installed on your system.
- **GNS3**: GNS3 installed and running on your local machine.

## 2. Setup GNS3

1.  **Launch GNS3**.
2.  Ensure the **Local Server** is running.
    - Check the "Servers Summary" pane in GNS3. You should see "Local" with a green light.
    - Note the IP and Port (usually `127.0.0.1:3080` or `localhost:3080`).
3.  **Create/Open Project**:
    - Create a new project in GNS3 named exactly: `Delta_Airport_Network`.
    - (Or note the name of your existing project, as you'll need it later).
4.  **Add Devices**:
    - At the very least, enable a few nodes (routers/switches) in your workspace so the script has something to discover.

## 3. Project Installation

Open your terminal (PowerShell) in the project folder (`c:/Users/Forke/OneDrive/Desktop/SRA`) and run:

```powershell
# Install Python dependencies
pip install -r requirements.txt
```

## 4. Configure the Project

You need to tell the Delta Project how to talk to GNS3.

1.  Open the file `src/config.py` in your code editor.
2.  Locate the `GNS3_CONFIG` dictionary.
3.  Update the values to match your local setup:

```python
GNS3_CONFIG = {
    "enabled": True,                  # Set to True
    "server_url": "http://localhost:3080",  # Your GNS3 local server URL
    "project_name": "Delta_Airport_Network", # Your GNS3 project name
    "api_version": "v2",
    "timeout": 10,
    "poll_interval": 5,
}
```

_Tip: If your GNS3 project has a different name, make sure to update `project_name` to match exactly._

## 5. Verify and Run

### Step A: Test the Connection

Run the included example script to verify everything is working before starting the full server.

```powershell
python examples/example_usage.py
```

- Select **Option 5** ("GNS3 Integration Demo") from the menu.
- If successful, it will say "Connected to GNS3!" and list the nodes found in your project.

### Step B: Run the Main Server

Once the test passes, start the main application:

```powershell
python src/main_server.py
```

The server is now running and monitoring your GNS3 topology!

## 6. Interact with the System

With `main_server.py` running, you can use `curl` or a web browser to check the status:

- **Health Check**: [http://localhost:5000/health](http://localhost:5000/health)
- **Network Status**: [http://localhost:5000/status](http://localhost:5000/status)
- **Current Decisions**: [http://localhost:5000/decisions](http://localhost:5000/decisions)

## 7. Monitoring the Network

Once connected, the system automatically starts monitoring your GNS3 nodes.

1.  **Metric Collection**:

    - The system polls devices every few seconds (default: 5s).
    - It looks for latency, bandwidth usage, and packet loss.
    - **Note**: If GNS3 is not connected or devices don't report data, the system falls back to **Simulation Mode**, generating realistic fake data for testing.

2.  **Viewing Data**:
    - **Real-time API**: Visit [http://localhost:5000/metrics](http://localhost:5000/metrics) to see the latest JSON data snapshot.
    - **Logs**: Check `logs/metrics.log` in the project folder. This file records every data point and is useful for debugging or historical analysis.

## 8. Executing Actions (Self-Healing)

The "Delta" in the project name refers to the ability to change the network state to fix problems. There are two modes for this:

### Mode A: Simulation (Default)

By default, the system runs in **Simulation Mode**.

- **How it works**: The AI analyzes metrics -> detects anomalies (like high latency) -> "decides" to fix it (e.g., "Reroute Traffic").
- **What happens**: The system **logs** the decision effectively pretending to fix it. No actual changes are made to your GNS3 routers.
- **Verification**: Check `logs/decisions.log` or [http://localhost:5000/decisions](http://localhost:5000/decisions) to see the AI protecting your network in real-time.

### Mode B: Real SDN Control (Advanced)

To actually control the network (block IPs, change routes), you must integrate an SDN Controller (Ryu).

1.  **Install/Run Ryu**: You need the Ryu SDN controller running (usually on port 8080).
2.  **Enable in Config**: Use `src/config.py`:
    ```python
    SDN_CONFIG = {
        "enabled": True,  # Change this to True
        "ryu_url": "http://localhost:8080",
        ...
    }
    ```
3.  **Effect**: When the AI makes a decision (e.g., "Block IP"), it sends an instruction to Ryu, which pushes OpenFlow rules to your GNS3 switches, instantly modifying the live network traffic.
