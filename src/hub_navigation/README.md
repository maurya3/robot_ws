# hub_navigation

Nav2 configuration for the iw_hub mobile base in Isaac Sim.

## Launch

```bash
# Requires Isaac playing + moveit.launch.py running (for /clock)
ros2 launch hub_navigation navigation.launch.py
```

## Contents

| Path | Purpose |
|------|---------|
| `launch/navigation.launch.py` | Nav2 + RViz + lidar merger |
| `launch/navigation_standalone.launch.py` | Nav2 only (bridges already running) |
| `params/nav2_params.yaml` | AMCL, DWB, costmaps |
| `maps/warehouse_map.yaml` | Occupancy grid |
| `rviz/navigation.rviz` | RViz config |

See [docs/NAVIGATION.md](../../docs/NAVIGATION.md).
