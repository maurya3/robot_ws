# Navigation (Nav2)

Nav2 stack for the **iw_hub** mobile base in Isaac Sim.

## Prerequisites

1. Isaac Sim playing (`ros2 launch isaac_bringup sim.launch.py`)
2. MoveIt stack running (`ros2 launch ur10e_moveit moveit.launch.py`) — provides `/clock`
3. Nav2 system packages installed (see [SETUP.md](SETUP.md))

## Launch

```bash
ros2 launch hub_navigation navigation.launch.py
```

Nav2 starts after **12 seconds** (`nav_startup_delay`) to allow Isaac topics to come up.

| Argument | Default | Description |
|----------|---------|-------------|
| `nav_startup_delay` | `12.0` | Seconds before Nav2 bringup |
| `use_sim_time` | `True` | Use `/clock` from sim |
| `map` | `warehouse_map.yaml` | Occupancy grid |
| `params_file` | `nav2_params.yaml` | Full Nav2 parameters |

## Nodes started

| Node | Package | Role |
|------|---------|------|
| `dual_laserscan_merger` | `isaac_bringup` | Merges front + rear lidar → `/scan` |
| Nav2 stack | `nav2_bringup` | AMCL, planner, controller, costmaps |
| RViz | `nav2_bringup` | Navigation visualization |

## Typical workflow

1. Launch Isaac Sim and wait for Play + navmesh bake.
2. Launch MoveIt stack.
3. Launch navigation.
4. In RViz: **2D Pose Estimate** to align AMCL with the robot spawn.
5. **Nav2 Goal** to send the robot.

## Key topics

| Topic | Description |
|-------|-------------|
| `/scan` | Merged 360° lidar (for AMCL) |
| `/chassis/odom` | Wheel odometry from Isaac |
| `/cmd_vel` | Velocity to iw_hub diff drive |
| `/clock` | Sim time (from `isaac_clock_bridge`) |

## Config files (`hub_navigation`)

| Path | Purpose |
|------|---------|
| `maps/warehouse_map.yaml` | Map metadata → `big_wh.png` |
| `params/nav2_params.yaml` | AMCL, DWB controller, costmaps |
| `rviz/navigation.rviz` | Nav2 RViz layout |
| `config/fastdds.xml` | Fast DDS profile for Isaac bridge |

## Standalone launch (no Isaac bridges)

If bridges are already running elsewhere:

```bash
ros2 launch hub_navigation navigation_standalone.launch.py
```
