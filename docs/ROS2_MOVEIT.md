# ROS 2 and MoveIt

## Launch files

### Isaac Sim — `isaac_bringup/launch/sim.launch.py`

```bash
ros2 launch isaac_bringup sim.launch.py
```

Opens `warehouse.usda`, presses Play, bakes navmesh. See [ISAAC_SIM.md](ISAAC_SIM.md).

### Main stack — `ur10e_moveit/launch/moveit.launch.py`

```bash
ros2 launch ur10e_moveit moveit.launch.py
```

| Argument | Default | Description |
|----------|---------|-------------|
| `use_sim_time` | `true` | Subscribe to `/clock` from `isaac_clock_bridge` |
| `launch_rviz` | `true` | Start RViz with MoveIt motion planning plugin |
| `launch_servo` | `false` | Include `servo_node` in this launch (5 s delay) |

**Nodes started:**

| Node | Package | Role |
|------|---------|------|
| `isaac_clock_bridge` | `isaac_bringup` | Publishes `/clock` |
| `robot_state_publisher` | `robot_state_publisher` | TF from URDF + `/joint_states` |
| `controller_manager` | `ros2_control` | Hardware interface + controllers |
| `move_group` | `moveit_ros_move_group` | Planning and execution |
| `rviz2_moveit` | `rviz2` | Visualization |
| `servo_node` | `moveit_servo` | Optional real-time control |

### Servo only — `ur10e_moveit/launch/servo.launch.py`

Run **after** the main stack and active controllers:

```bash
ros2 launch ur10e_moveit servo.launch.py
```

Only one `servo_node` instance should run at a time.

### Navigation — `hub_navigation/launch/navigation.launch.py`

```bash
ros2 launch hub_navigation navigation.launch.py
```

Requires Isaac playing and `moveit.launch.py` running (for `/clock`). See [NAVIGATION.md](NAVIGATION.md).

## Controllers

Configured in `ur10e_moveit/config/ur10e_controllers.yaml`:

| Controller | Type | Joints |
|------------|------|--------|
| `joint_state_broadcaster` | `JointStateBroadcaster` | All hw joints |
| `joint_trajectory_controller` | `JointTrajectoryController` | 6 arm joints |
| `gripper_controller` | `GripperActionController` | `finger_joint` |

Verify:

```bash
ros2 control list_controllers
```

Expected state: all **active**.

MoveIt action mapping (`config/moveit_controllers.yaml`):

| MoveIt controller | ROS action |
|-------------------|------------|
| `joint_trajectory_controller` | `/joint_trajectory_controller/follow_joint_trajectory` |
| `gripper_controller` | `/gripper_controller/gripper_cmd` |

## MoveIt in RViz

1. Launch Isaac Sim and main stack.
2. In the **MotionPlanning** panel:
   - Planning group: **`ur_manipulator`** (arm) or **`gripper`**
   - Ensure **Start** state matches sim (use "Update" if needed).
3. Drag the interactive marker, **Plan**, then **Execute**.

### Named group states (gripper)

| State | `finger_joint` |
|-------|----------------|
| `open` | 0.0 |
| `closed` | 0.7 |

## Python helper nodes (`ur10e_moveit`)

| Executable | Purpose |
|------------|---------|
| `servo_twist_pub` | Stamped twist commands for Servo |
| `servo_joint_pub` | Stamped joint jog for Servo |

Sim bridge nodes live in **`isaac_bringup`**: `isaac_clock_bridge`, `dual_laserscan_merger`.

## Joint limits

| File | Format | Used by |
|------|--------|---------|
| `config/ur10e_joint_limits.yaml` | `!degrees` tags | URDF xacro |
| `config/joint_limits.yaml` | Plain radians | MoveIt launch (`yaml.safe_load`) |

Teach pendant values (all 6 arm joints): ±363°, 191°/s.

## Concurrent arm + base operation

- **Arm:** `/joint_trajectory_controller` → `/isaac_joint_commands`
- **Base:** `/cmd_vel` → iw_hub differential drive (independent OmniGraph)
- **Nav2:** `hub_navigation` → `/cmd_vel_smoothed` → collision monitor → `/cmd_vel`

All can run simultaneously. Avoid conflicting commands on the same joints.
