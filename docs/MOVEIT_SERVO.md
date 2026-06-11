# MoveIt Servo

Real-time Cartesian twist and joint jog control for the UR10e arm in Isaac Sim.

## Prerequisites

1. Isaac Sim playing `warehouse.usda`
2. Main launch running with controllers **active**
3. Single `servo_node` instance

```bash
# Terminal 1 — main stack
ros2 launch ur10e_moveit moveit.launch.py

# Terminal 2 — servo (or use launch_servo:=true in main launch)
ros2 launch ur10e_moveit servo.launch.py
```

## Command types

Switch mode via service:

```bash
ros2 service call /servo_node/switch_command_type \
  moveit_msgs/srv/ServoCommandType "{command_type: N}"
```

| `command_type` | Mode |
|----------------|------|
| `0` | `JOINT_JOG` — `control_msgs/JointJog` on `/servo_node/delta_joint_cmds` |
| `1` | `TWIST` — `geometry_msgs/TwistStamped` on `/servo_node/delta_twist_cmds` |
| `2` | `POSE` — pose deltas |

## Cartesian twist (tool frame)

**Do not use `ros2 topic pub`** for twist commands when `use_sim_time:=true` — it sends `stamp=(0,0)` which Servo ignores.

Use the helper node (stamps messages from `/clock`):

```bash
# 1. Switch to twist mode
ros2 service call /servo_node/switch_command_type \
  moveit_msgs/srv/ServoCommandType "{command_type: 1}"

# 2. Stream commands (default frame: tool0)
ros2 run ur10e_moveit servo_twist_pub --ros-args -p linear_z:=0.05
```

### `servo_twist_pub` parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `topic` | `/servo_node/delta_twist_cmds` | Output topic |
| `frame_id` | `tool0` | Twist frame (matches `robot_link_command_frame`) |
| `rate` | `20.0` | Publish rate (Hz) |
| `linear_x/y/z` | `0, 0, 0.05` | Linear velocity (m/s) |
| `angular_x/y/z` | `0` | Angular velocity (rad/s) |

## Joint jog

Escape singularities or unwind accumulated joint angles:

```bash
ros2 service call /servo_node/switch_command_type \
  moveit_msgs/srv/ServoCommandType "{command_type: 0}"

ros2 run ur10e_moveit servo_joint_pub --ros-args \
  -p joint_name:=wrist_2_joint -p velocity:=0.3
```

### `servo_joint_pub` parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `topic` | `/servo_node/delta_joint_cmds` | Output topic |
| `frame_id` | `tool0` | Header frame |
| `rate` | `20.0` | Publish rate (Hz) |
| `joint_name` | `wrist_2_joint` | Joint to jog |
| `velocity` | `0.3` | rad/s (`speed_units` mode) |

## Data flow

```
servo_twist_pub / servo_joint_pub / RViz
        │
        ▼
   servo_node  (MoveIt Servo)
        │
        ▼
/joint_trajectory_controller/joint_trajectory
        │
        ▼
   ros2_control  →  /isaac_joint_commands  →  Isaac Sim
```

## Configuration — `config/ur_servo.yaml`

Key settings:

| Parameter | Value | Notes |
|-----------|-------|-------|
| `command_out_type` | `trajectory_msgs/JointTrajectory` | Topic-based, not action |
| `command_out_topic` | `/joint_trajectory_controller/joint_trajectory` | |
| `robot_link_command_frame` | `tool0` | Twist expressed in EE frame |
| `publish_period` | `0.01` | 100 Hz; matches `update_period` in launch |
| `smoothing_filter_plugin_name` | `AccelerationLimitedPlugin` | Requires `planning_group_name` at node level |

Singularity thresholds (relaxed for sim):

- `lower_singularity_threshold`: 500
- `hard_stop_singularity_threshold`: 2000

## Monitor status

```bash
ros2 topic echo /servo_node/status
```

| Code | Meaning |
|------|---------|
| `0` | No warnings |
| `1` | Decelerating near singularity |
| `2` | Halt — singularity |
| `6` | Halt — joint bound |

## Recommended workflow

1. **Start** arm in a non-singular pose (`wrist_2_joint` ≠ 0).
2. **Joint jog** if needed to escape wrist alignment singularity.
3. **Switch** to twist mode.
4. **Stream** stamped twists at moderate speed (`linear` scale 0.2 in config).
5. If joint limit warnings appear, **jog back** or flip twist sign — see [TROUBLESHOOTING.md](TROUBLESHOOTING.md).

## Singularity note (UR wrist)

When `wrist_2_joint ≈ 0`, wrist axes 4 and 6 align. Cartesian Servo will halt — this is correct behavior. Use joint jog on `wrist_2_joint` first.
