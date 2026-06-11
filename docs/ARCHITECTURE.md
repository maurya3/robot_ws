# Architecture

## Overview

The system connects four layers:

1. **Isaac Sim** — physics, OmniGraph ROS 2 bridges, articulation control
2. **ros2_control** — `joint_trajectory_controller`, gripper controller
3. **MoveIt 2** — motion planning, optional Servo
4. **Nav2** — autonomous navigation for iw_hub base

## Workspace packages

```
src/
├── isaac_bringup/       # Sim launcher + clock + lidar merger
├── ur10e_moveit/        # Arm MoveIt + ros2_control
├── hub_navigation/      # Nav2
├── warehouse_scenes/    # USD scene (installed to share/)
└── robotiq_gripper/     # Gripper URDF
```

## Data flow

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           NVIDIA Isaac Sim                                  │
│  warehouse.usda (warehouse_scenes package)                                  │
│  ┌──────────────────┐    ┌─────────────────────────────────────────────┐   │
│  │ iw_hub_ROS       │    │ ur10e_robotiq2f_140_ROS                      │   │
│  │ diff drive       │    │ ur_action_graph                             │   │
│  │ ← /cmd_vel       │    │  /isaac_joint_states ↔ /isaac_joint_commands│   │
│  │ lidar, odom      │    └─────────────────────────────────────────────┘   │
│  └──────────────────┘                                                       │
└─────────┬───────────────────────┬───────────────────────────────────────────┘
          │                       │
    /cmd_vel, /chassis/odom   /isaac_joint_states
    /front_2d_lidar/scan      /isaac_joint_commands
    /back_2d_lidar/scan              │
          │                          │
┌─────────┼──────────────────────────┼────────────────────────────────────────┐
│         │      ROS 2 Jazzy         │                                        │
│         │                          ▼                                        │
│  ┌──────┴──────────┐      ┌───────────────────┐                            │
│  │ hub_navigation  │      │ ros2_control_node │                            │
│  │ Nav2 → cmd_vel  │      │ JointStateTopic   │                            │
│  └─────────────────┘      │ System            │                            │
│         ▲                 └─────────┬─────────┘                            │
│  dual_laserscan_merger            │                                        │
│  (isaac_bringup)                  ▼                                        │
│                          move_group + controllers                          │
│                                                                            │
│  isaac_clock_bridge (isaac_bringup): /isaac_joint_states → /clock         │
└────────────────────────────────────────────────────────────────────────────┘
```

## Hardware interface

**`joint_state_topic_hardware_interface/JointStateTopicSystem`** (ROS 2 Jazzy):

| Direction | Topic | Message |
|-----------|-------|---------|
| Isaac → ROS | `/isaac_joint_states` | `sensor_msgs/JointState` |
| ROS → Isaac | `/isaac_joint_commands` | `sensor_msgs/JointState` |

Configured in `ur10e_moveit/config/ur10e_isaac.ros2_control.xacro`.

## Robot model

| Component | Source |
|-----------|--------|
| UR10e arm | `ur_description` (apt) |
| Robotiq 2F-140 | `robotiq_gripper` (workspace) |
| Combined URDF | `ur10e_moveit/config/ur10e_robotiq2f140.urdf.xacro` |
| SRDF | `ur10e_moveit/config/ur10e_robotiq2f140.srdf.xacro` |

### Planning groups

| Group | Joints | Controller |
|-------|--------|------------|
| `ur_manipulator` | 6 arm joints | `joint_trajectory_controller` |
| `gripper` | `finger_joint` | `gripper_controller` |

## Sim time

`isaac_bringup/isaac_clock_bridge` publishes `/clock` from `/isaac_joint_states` with monotonic filtering. Started by `moveit.launch.py`. All ROS nodes use `use_sim_time:=true`.

## Mobile base + arm coupling

In `warehouse.usda`:

- UR arm welded to iw_hub lift (`iw_hub_ROS` articulation root)
- `ur_action_graph.articulation_controller.targetPrim` → `</World/iw_hub_ROS>`
- Base motion via differential drive on `/cmd_vel`

## Startup sequence

| Step | Command |
|------|---------|
| 1 | `ros2 launch isaac_bringup sim.launch.py` |
| 2 | `ros2 launch ur10e_moveit moveit.launch.py` |
| 3 | `ros2 launch hub_navigation navigation.launch.py` (optional) |
| 4 | `ros2 launch ur10e_moveit servo.launch.py` (optional) |

### moveit.launch.py timing

| Delay | Action |
|-------|--------|
| 0 s | `isaac_clock_bridge`, `robot_state_publisher`, `controller_manager` |
| 2.5 s | Spawn `joint_state_broadcaster` |
| 3.5 s | Spawn arm + gripper controllers |
| 2.0 s after RSP | `move_group`, RViz |
| 5.0 s after CM (optional) | `servo_node` |

Isaac Sim must be **playing** before controllers activate.
