# Running Ryu/os-ken SDN Controller

## Installation

✅ **os-ken** is already installed (Python 3.12 compatible fork of Ryu)

## Quick Start

### 1. Start the os-ken Controller

Run the controller with REST API and simple switch application:

```bash
ryu-manager --ofp-tcp-listen-port=6633 --wsapi-port=8080 ryu.app.ofctl_rest ryu.app.simple_switch_13
```

**Note:** Even though we installed `os-ken`, the command is still `ryu-manager` for compatibility.

If `ryu-manager` is not found, use:

```bash
python -m ryu.cmd.manager --ofp-tcp-listen-port=6633 --wsapi-port=8080 ryu.app.ofctl_rest ryu.app.simple_switch_13
```

### 2. Parameters Explained

- `--ofp-tcp-listen-port=6633` - OpenFlow port for switches to connect
- `--wsapi-port=8080` - REST API port for Delta Project to control
- `ryu.app.ofctl_rest` - Provides REST API
- `ryu.app.simple_switch_13` - Basic OpenFlow 1.3 switch logic

## Testing the Controller

### Check if controller is running:

```bash
curl http://localhost:8080/stats/switches
```

Should return list of connected switches (empty array `[]` if no switches connected).

### Get flow stats:

```bash
curl http://localhost:8080/stats/flow/1
```

Replace `1` with your switch datapath ID.

## Integration with Delta Project

### Enable SDN in Delta Project

Edit `src/config.py`:

```python
SDN_CONFIG = {
    "enabled": True,  # Change to True
    "controller_type": "ryu",
    "ryu_url": "http://localhost:8080",
    "openflow_version": "1.3",
    "flow_priority_base": 1000,
    "flow_timeout": 300,
}
```

### Start Delta Server with SDN

```bash
python src/main_server.py
```

The server will now connect to the Ryu controller and execute real network actions!

## Testing with Mininet (Optional)

If you have Mininet installed (Linux/WSL), you can create a virtual network:

```bash
# Create simple topology with 3 switches
sudo mn --controller=remote,ip=127.0.0.1,port=6633 --switch ovsk,protocols=OpenFlow13 --topo tree,2

# In mininet console, test connectivity
mininet> pingall
```

## Advanced Controller Applications

### Custom Controller for Delta Project

Create `custom_controller.py`:

```python
from ryu.base import app_manager
from ryu.controller import ofp_event
from ryu.controller.handler import CONFIG_DISPATCHER, MAIN_DISPATCHER
from ryu.controller.handler import set_ev_cls
from ryu.ofproto import ofproto_v1_3
from ryu.lib.packet import packet, ethernet, ether_types

class DeltaController(app_manager.RyuApp):
    OFP_VERSIONS = [ofproto_v1_3.OFP_VERSION]

    def __init__(self, *args, **kwargs):
        super(DeltaController, self).__init__(*args, **kwargs)
        self.mac_to_port = {}

    @set_ev_cls(ofp_event.EventOFPSwitchFeatures, CONFIG_DISPATCHER)
    def switch_features_handler(self, ev):
        datapath = ev.msg.datapath
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser

        # Install table-miss flow entry
        match = parser.OFPMatch()
        actions = [parser.OFPActionOutput(ofproto.OFPP_CONTROLLER,
                                         ofproto.OFPCML_NO_BUFFER)]
        self.add_flow(datapath, 0, match, actions)

    def add_flow(self, datapath, priority, match, actions):
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser

        inst = [parser.OFPInstructionActions(ofproto.OFPIT_APPLY_ACTIONS,
                                            actions)]
        mod = parser.OFPFlowMod(datapath=datapath, priority=priority,
                                match=match, instructions=inst)
        datapath.send_msg(mod)
```

Run it:

```bash
ryu-manager custom_controller.py --ofp-tcp-listen-port=6633 --wsapi-port=8080
```

## Troubleshooting

### Controller not starting?

1. Check if port 8080 is already in use:

   ```bash
   netstat -ano | findstr :8080
   ```

2. Use different port:
   ```bash
   ryu-manager --wsapi-port=8888 ryu.app.ofctl_rest
   ```
   Then update `src/config.py` to use port 8888.

### No switches connecting?

1. Ensure OpenFlow switches are configured to connect to `tcp:127.0.0.1:6633`
2. Check firewall settings
3. For GNS3, configure Open vSwitch devices

### Delta Project can't connect?

1. Verify controller is running: `curl http://localhost:8080/stats/switches`
2. Check `SDN_CONFIG` in `src/config.py`
3. Review logs in `logs/system.log`

## REST API Reference

### Get All Switches

```bash
GET http://localhost:8080/stats/switches
```

### Get Flow Stats for Switch

```bash
GET http://localhost:8080/stats/flow/{dpid}
```

### Add Flow Entry

```bash
POST http://localhost:8080/stats/flowentry/add
Content-Type: application/json

{
    "dpid": 1,
    "priority": 1000,
    "match": {
        "ipv4_src": "10.0.0.1"
    },
    "actions": [
        {
            "type": "OUTPUT",
            "port": 2
        }
    ]
}
```

### Delete Flow Entry

```bash
POST http://localhost:8080/stats/flowentry/delete
Content-Type: application/json

{
    "dpid": 1,
    "match": {
        "ipv4_src": "10.0.0.1"
    }
}
```

## Next Steps

1. ✅ os-ken installed
2. ⬜ Start Ryu controller
3. ⬜ Enable SDN in Delta config
4. ⬜ Set up GNS3 topology with OpenFlow switches
5. ⬜ Test network actions with Delta Project

For GNS3 topology setup, see: `docs/topology_setup.md`
