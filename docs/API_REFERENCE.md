# API Reference

The Delta Server exposes a comprehensive REST API for monitoring, simulation, and control.

**Base URL**: `http://localhost:5000`

## System Status

### GET `/health`

Returns the operational health of the server.
**Response**:

```json
{
  "status": "healthy",
  "service": "Delta Project Server",
  "version": "1.0.0"
}
```

### GET `/status`

Returns detailed system statistics.
**Response**:

```json
{
  "state": "running",
  "decisions_count": 142,
  "anomalies_detected": 5,
  "ai_servers_trained": true,
  "gns3_connected": false,
  "sdn_connected": false
}
```

---

## Metrics & Decisions

### GET `/metrics`

Retrieves the latest aggregated network telemetry.
**Response**:

```json
{
  "latency": 45.2,
  "bandwidth": 88.5,
  "packet_loss": 0.01,
  "connection_count": 120,
  "timestamp": 1734794200.5
}
```

### GET `/performance`

Retrieves SRA Key Performance Indicators (Phase 5).
**Response**:

```json
{
  "mean_recovery_time": 2.45,
  "detection_accuracy": 0.96,
  "stability_score": 0.92,
  "decision_efficiency": 0.88,
  "kpi_status": {
    "recovery_time_ok": true,
    "accuracy_ok": true,
    "stability_ok": true
  }
}
```

### GET `/decisions`

Returns a history of recent SRA decisions.
**Parameters**:

- `count` (int, default=10): Number of records to return.

**Response**:

```json
{
  "count": 1,
  "decisions": [
    {
      "timestamp": 1734794205.1,
      "decision": "block",
      "metadata": {
        "cs": 0.45,
        "entropy": 0.8,
        "sra_weights": [0.2, 0.5, 0.3],
        "energy": 1.2
      }
    }
  ]
}
```

---

## Simulation Control

### POST `/simulate/attack`

Triggers a simulated DDoS attack pattern in the metrics collector.
**Response**: `{"message": "DDoS attack simulated"}`

### POST `/simulate/failure`

Triggers a simulated link failure pattern.
**Response**: `{"message": "Link failure simulated"}`

### POST `/simulate/congestion`

Triggers a simulated network congestion pattern.
**Response**: `{"message": "Network congestion simulated"}`

### POST `/clear_anomaly`

Resets metrics to normal operating ranges.
**Response**: `{"message": "Anomaly cleared"}`

---

## Infrastructure

### GET `/gns3/topology`

Returns the discovered network graph from GNS3.
**Response**: GNS3 JSON topology object.

### GET `/sdn/flows`

Returns OpenFlow table statistics from the SDN controller.
**Response**: JSON object keyed by Switch DPID.
