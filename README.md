# robot_ws — Isaac Sim Warehouse Robot

ROS 2 Jazzy workspace: **UR10e** manipulator + **Robotiq 2F-140** gripper on an **iw_hub** mobile base in an Isaac Sim warehouse scene.

![Isaac Sim warehouse demo — UR10e MoveIt, iw_hub navigation, and warehouse actors](docs/assets/project_demo.gif)

*Demo: Isaac Sim warehouse scene with mobile base navigation, UR10e MoveIt, and animated warehouse characters.*

## Quick start

**Prerequisites:** [Isaac Sim 5.1+](https://developer.nvidia.com/isaac-sim) at `~/isaac-sim`, ROS 2 Jazzy, Nav2 and MoveIt system packages (see [docs/SETUP.md](docs/SETUP.md)).

```bash
conda deactivate
source /opt/ros/jazzy/setup.bash
cd robot_ws
colcon build --symlink-install
source install/setup.bash

# Terminal 1 — Isaac Sim (opens warehouse scene, presses Play)
ros2 launch isaac_bringup sim.launch.py

# Terminal 2 — MoveIt + ros2_control
ros2 launch ur10e_moveit moveit.launch.py

# Terminal 3 — Nav2 (optional)
ros2 launch hub_navigation navigation.launch.py
```

Full command reference: [COMMANDS.txt](COMMANDS.txt)

## Workspace layout

```
robot_ws/
├── README.md
├── COMMANDS.txt
├── docs/
└── src/
    ├── isaac_bringup/       # Launch Isaac Sim, sim clock, lidar merger
    ├── ur10e_moveit/        # MoveIt + ros2_control + Servo
    ├── hub_navigation/      # Nav2 for iw_hub base
    ├── warehouse_scenes/    # USD scene + local assets (installed to share/)
    └── robotiq_gripper/     # Gripper URDF meshes
```

## Packages

| Package | Role |
|---------|------|
| `isaac_bringup` | Isaac Sim launcher, `/clock` bridge, dual-lidar merger |
| `ur10e_moveit` | URDF/SRDF, controllers, MoveIt, Servo helpers |
| `hub_navigation` | Nav2 maps, params, RViz |
| `warehouse_scenes` | `warehouse.usda` scene and bundled assets |
| `robotiq_gripper` | Robotiq 2F-140 description |

## Documentation

| Document | Description |
|----------|-------------|
| [docs/SETUP.md](docs/SETUP.md) | Dependencies and build |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | System design |
| [docs/ISAAC_SIM.md](docs/ISAAC_SIM.md) | Scene and OmniGraph |
| [docs/ROS2_MOVEIT.md](docs/ROS2_MOVEIT.md) | MoveIt usage |
| [docs/MOVEIT_SERVO.md](docs/MOVEIT_SERVO.md) | Servo jog / twist |
| [docs/NAVIGATION.md](docs/NAVIGATION.md) | Nav2 mobile base |
| [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) | Common issues |

## License

Project packages: BSD-3-Clause / Apache-2.0 as noted per package. Isaac CDN assets and third-party robot models retain their own licenses.
