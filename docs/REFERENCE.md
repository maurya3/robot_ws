# Reference

## Workspace packages

| Package | Type | Contents |
|---------|------|----------|
| `isaac_bringup` | Python | Isaac Sim launcher, `isaac_clock_bridge`, `dual_laserscan_merger` |
| `ur10e_moveit` | Python | MoveIt config, controllers, Servo helpers |
| `hub_navigation` | CMake | Nav2 maps, params, launch files |
| `warehouse_scenes` | CMake | `warehouse.usda` + `assets/` |
| `robotiq_gripper` | CMake | Robotiq 2F-140 URDF and meshes |

## Launch commands

| Command | Purpose |
|---------|---------|
| `ros2 launch isaac_bringup sim.launch.py` | Isaac Sim + warehouse scene |
| `ros2 launch ur10e_moveit moveit.launch.py` | MoveIt + ros2_control |
| `ros2 launch ur10e_moveit servo.launch.py` | MoveIt Servo |
| `ros2 launch hub_navigation navigation.launch.py` | Nav2 + RViz |

## ROS topics

### Isaac Sim (OmniGraph)

| Topic | Type | Direction | Description |
|-------|------|-----------|-------------|
| `/isaac_joint_states` | `sensor_msgs/JointState` | Sim → ROS | Actual joint positions |
| `/isaac_joint_commands` | `sensor_msgs/JointState` | ROS → Sim | Commanded positions |
| `/cmd_vel` | `geometry_msgs/Twist` | ROS → Sim | iw_hub differential drive |
| `/chassis/odom` | `nav_msgs/Odometry` | Sim → ROS | Wheel odometry |
| `/front_2d_lidar/scan` | `sensor_msgs/LaserScan` | Sim → ROS | Front lidar |
| `/back_2d_lidar/scan` | `sensor_msgs/LaserScan` | Sim → ROS | Rear lidar |
| `/scan` | `sensor_msgs/LaserScan` | ROS → ROS | Merged lidar (merger node) |

### ros2_control / standard

| Topic | Type | Description |
|-------|------|-------------|
| `/joint_states` | `sensor_msgs/JointState` | `joint_state_broadcaster` |
| `/joint_trajectory_controller/joint_trajectory` | `trajectory_msgs/JointTrajectory` | Servo input |
| `/clock` | `rosgraph_msgs/Clock` | Sim time (`isaac_clock_bridge`) |
| `/cmd_vel_smoothed` | `geometry_msgs/Twist` | Nav2 velocity output |

### MoveIt Servo

| Topic | Type | Description |
|-------|------|-------------|
| `/servo_node/delta_twist_cmds` | `geometry_msgs/TwistStamped` | Cartesian velocity |
| `/servo_node/delta_joint_cmds` | `control_msgs/JointJog` | Joint jog |
| `/servo_node/status` | `std_msgs/Int8` | Status code |

## ROS services

| Service | Type | Description |
|---------|------|-------------|
| `/servo_node/switch_command_type` | `moveit_msgs/srv/ServoCommandType` | JOINT_JOG / TWIST / POSE |
| `/servo_node/start_servo` | `std_srvs/srv/Trigger` | Start servoing |
| `/servo_node/stop_servo` | `std_srvs/srv/Trigger` | Stop servoing |

## ROS actions

| Action | Type | Description |
|--------|------|-------------|
| `/joint_trajectory_controller/follow_joint_trajectory` | `control_msgs/FollowJointTrajectory` | Arm trajectory |
| `/gripper_controller/gripper_cmd` | `control_msgs/GripperCommand` | Gripper |
| `/move_action` | `moveit_msgs/MoveGroup` | MoveIt plan & execute |
| `/navigate_to_pose` | `nav2_msgs/NavigateToPose` | Nav2 goal |

## Joint names

### Arm (`ur_manipulator`)

`shoulder_pan_joint`, `shoulder_lift_joint`, `elbow_joint`, `wrist_1_joint`, `wrist_2_joint`, `wrist_3_joint`

### Gripper

| Joint | Open | Closed |
|-------|------|--------|
| `finger_joint` | 0.0 | 0.7 |

## Config file map

### `ur10e_moveit/config/`

| File | Purpose |
|------|---------|
| `ur10e_robotiq2f140.urdf.xacro` | Full robot URDF |
| `ur10e_robotiq2f140.srdf.xacro` | MoveIt semantic model |
| `ur10e_isaac.ros2_control.xacro` | `JointStateTopicSystem` hardware |
| `ur10e_controllers.yaml` | ros2_control controllers |
| `moveit_controllers.yaml` | MoveIt ↔ controller mapping |
| `ur_servo.yaml` | MoveIt Servo parameters |

### `hub_navigation/`

| File | Purpose |
|------|---------|
| `params/nav2_params.yaml` | Nav2 stack parameters |
| `maps/warehouse_map.yaml` | Occupancy grid metadata |
| `maps/big_wh.png` | Map image |
| `config/fastdds.xml` | DDS tuning |

### `warehouse_scenes/scenes/`

| File | Purpose |
|------|---------|
| `warehouse.usda` | Primary Isaac Sim scene |
| `command.txt` | Actor SDG character commands |
| `assets/` | Local USD and Python scripts |

## Python executables

### `isaac_bringup`

| Executable | Module |
|------------|--------|
| `run_isaacsim` | Spawns Isaac Sim from launch |
| `isaac_clock_bridge` | `/clock` from joint state stamps |
| `dual_laserscan_merger` | Front + rear → `/scan` |

### `ur10e_moveit`

| Executable | Module |
|------------|--------|
| `servo_twist_pub` | Stamped Cartesian commands |
| `servo_joint_pub` | Stamped joint jog |

## TF frames

| Frame | Notes |
|-------|-------|
| `world` | URDF root |
| `base_link` | Arm base (moves with iw_hub in sim) |
| `tool0` | UR flange |
| `robotiq_arg2f_base_link` | Gripper base |
| `odom` | Published by Isaac iw_hub |

## Installed scene path

After build:

```bash
ros2 pkg prefix warehouse_scenes
# → .../share/warehouse_scenes/scenes/warehouse.usda
```
