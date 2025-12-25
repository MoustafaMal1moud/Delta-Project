# Connecting Delta Project to Local GNS3

This guide details how to connect the Delta Project to a GNS3 server running locally on your machine.

## Prerequisites

1.  **GNS3 Installed**: Ensure GNS3 is installed and running.
2.  **Local Server**: GNS3 should be running a local server (usually on port 3080).
3.  **Project Created**: A project named `Delta_Airport_Network` (or similar) should exist in GNS3.

## Step 1: Verify GNS3 Local Server

Open GNS3 and check the **Servers Summary** pane. You should see "Local" with a green indicator.

- **Host**: Usually `127.0.0.1` or `localhost`
- **Port**: Usually `3080`

You can verify connectivity by opening this URL in your browser:
[http://localhost:3080/v2/version](http://localhost:3080/v2/version)

If you get a JSON response with version info, your local server is accessible.

## Step 2: Configure Delta Project

Open `src/config.py` in the Delta Project.

Find the `GNS3_CONFIG` section and update it:

```python
GNS3_CONFIG = {
    "enabled": True,  # <--- Change to True
    "server_url": "http://localhost:3080", # <--- Ensure this matches your GNS3
    "project_name": "Delta_Airport_Network", # <--- Must match your GNS3 project name exactly
    "api_version": "v2",
    "timeout": 10,
    "poll_interval": 5,
}
```

## Step 3: Run the Integration Demo

We have a built-in script to test the connection.

1.  Open a terminal in the project root.
2.  Run the example script:

```bash
python examples/example_usage.py
```

3.  Select option **5** ("GNS3 Integration Demo").

**Success Output:**

```
Connecting to GNS3 server...
   Connected to GNS3!

Discovering network topology...
  Nodes: 5
  Links: 4

   GNS3 integration working!
```

**Failure Output:**
If it fails, it will print an error message. Common causes:

- **Connection Refused**: GNS3 is not running or port is wrong.
- **Project Not Found**: The `project_name` in config doesn't match GNS3.

## Step 4: Running the Full System

Once the demo works, you can run the main server:

```bash
python src/main_server.py
```

The server will now automatically:

1.  Connect to GNS3.
2.  Discover nodes (Routers, Switches).
3.  Start monitoring them (if they support SNMP/API).
4.  Apply decisions (if SDN is configured).

## Troubleshooting

### "Connection refused"

- Is GNS3 running?
- Is the "Local Server" enabled in GNS3 preferences?
- Check if port 3080 is used by another app.

### "Project not found"

- Check the project name in GNS3 (case-sensitive).
- Ensure the project is **Open** in GNS3.

### "No nodes found"

- Ensure you have dragged devices into the GNS3 workspace.
- Ensure the devices are **Started** (Green icons).
