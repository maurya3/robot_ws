# warehouse_scenes

Isaac Sim USD scene and bundled local assets. Installed to `share/warehouse_scenes/scenes/`.

## Contents

| File | Purpose |
|------|---------|
| `scenes/warehouse.usda` | Main scene (UR10e + iw_hub + warehouse) |
| `scenes/command.txt` | Character movement commands (Actor SDG / omni.anim.people) |
| `scenes/ira_config.yaml` | Actor SDG / IRA panel configuration |
| `scenes/assets/` | Local USD sublayers, character scripts |

## Usage

Do not open by path manually — use the ROS launch so paths resolve on any machine:

```bash
ros2 launch isaac_bringup sim.launch.py
```

Scene path after build:

```bash
$(ros2 pkg prefix warehouse_scenes)/share/warehouse_scenes/scenes/warehouse.usda
```

See [docs/ISAAC_SIM.md](../../docs/ISAAC_SIM.md).
