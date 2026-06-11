# Troubleshooting

## Launch and build

### `ConstructorError: could not determine a constructor for the tag '!degrees'`

**Cause:** `config/joint_limits.yaml` used `!degrees` tags; MoveIt launch loads it with `yaml.safe_load()`.

**Fix:** Use plain radians in `joint_limits.yaml`. Keep `!degrees` only in `ur10e_joint_limits.yaml` (URDF/xacro).

### `Cannot infer URDF from ur_moveit_config`

**Cause:** `MoveItConfigsBuilder` warning when custom paths are used.

**Fix:** Ensure `.robot_description(...)` points to `ur10e_robotiq2f140.urdf.xacro` (fixed in main launch). Rebuild and restart.

### Controllers fail to activate / timeout

**Causes:**

- Isaac Sim not playing → no `/isaac_joint_states`
- `/clock` not advancing → `use_sim_time` nodes blocked

**Checks:**

```bash
ros2 topic hz /isaac_joint_states
ros2 topic hz /clock
ros2 control list_controllers
```

**Fix:** Press Play in Isaac; ensure `moveit.launch.py` is running (starts `isaac_clock_bridge` from `isaac_bringup`).

### `rclpy` import errors with conda active

**Cause:** Conda Python 3.11 vs ROS Jazzy Python 3.12.

**Fix:**

```bash
conda deactivate
unset PYTHONPATH CONDA_PREFIX
source /opt/ros/jazzy/setup.bash
source install/setup.bash
```

## Isaac Sim

### Arm does not move; `SingleArticulation(root_joint)` / `list index out of range`

**Cause:** `articulation_controller.targetPrim` points to wrong articulation root.

**Fix:** In `warehouse.usda`, set `targetPrim = </World/iw_hub_ROS>` and connect dynamic `jointNames`. Full scene reopen required.

### Mobile base does not respond to `/cmd_vel`

**Cause:** Broken `differential_controller_01.execIn` wiring.

**Fix:** Connect `execIn` to `ros2_subscribe_twist.outputs:execOut`, not `on_playback_tick`.

### Changes to USD have no effect

**Fix:** **File → New → Open** (full reload), not layer reload.

## MoveIt

### Plan succeeds but execute does nothing

**Checks:**

```bash
ros2 topic echo /isaac_joint_commands
ros2 control list_controllers  # joint_trajectory_controller active?
```

**Causes:** Controller inactive; Isaac not playing; command topic mismatch.

### RViz robot diverges from sim

**Cause:** TF / joint state mismatch or sim time jumps.

**Fix:** Confirm `/joint_states` matches `/isaac_joint_states` (via hardware interface). Restart after sim reset.

### TF warnings: `world` and `odom` disconnected

**Cause:** URDF uses `world` → `base_link`; Isaac iw_hub publishes separate `odom`/`chassis` TF.

**Impact:** Noisy logs; arm planning in `base_link` usually still works.

**Mitigation:** Optional static transform or namespace alignment (advanced).

## MoveIt Servo

### Robot does not move with Servo

| Symptom | Fix |
|---------|-----|
| No motion at all | Use `servo_twist_pub`, not `ros2 topic pub` (stamp must match sim time) |
| `command_type` wrong | Call `switch_command_type` service first |
| Duplicate `servo_node` | Kill extra instance; only one publisher allowed |
| Controllers inactive | Wait for spawners; check `ros2 control list_controllers` |

### `Very close to a singularity, emergency stop` (spam)

**Cause:** `wrist_2_joint ≈ 0` (UR wrist singularity) or Cartesian command into singular direction.

**Fix:**

```bash
ros2 service call /servo_node/switch_command_type \
  moveit_msgs/srv/ServoCommandType "{command_type: 0}"

ros2 run ur10e_moveit servo_joint_pub --ros-args \
  -p joint_name:=wrist_2_joint -p velocity:=0.3
```

Then switch back to twist mode.

### `Joint position limit reached on joints: wrist_1_joint` (spam)

**Cause:** Joint angles accumulated far from zero (e.g. `wrist_1` ≈ 5 rad) and twist commands push further toward limit.

**Fix:**

```bash
ros2 run ur10e_moveit servo_joint_pub --ros-args \
  -p joint_name:=wrist_1_joint -p velocity:=-0.3
```

Or use opposite twist: `-p linear_z:=-0.05`. Re-home via MoveIt if needed.

### Servo crash on startup — `AccelerationLimitedPlugin`

**Cause:** Missing node-level params.

**Fix:** Launch must pass `update_period: 0.01` and `planning_group_name: ur_manipulator` (already in launch files).

## RViz

### Segfault on shutdown with sim time

**Cause:** Time jump when Isaac stops.

**Mitigation:** `isaac_clock_bridge` monotonic filter; stop Servo before stopping sim.

## Navigation

### Robot does not move / "Failed to make progress"

**Checks:**

```bash
ros2 topic echo /cmd_vel
ros2 topic hz /scan
ros2 topic hz /clock
```

**Causes:** AMCL pose wrong (set 2D Pose Estimate); MoveIt not running (no `/clock`); Isaac not playing.

### No `/scan` topic

**Fix:** Ensure `hub_navigation navigation.launch.py` is running (starts `dual_laserscan_merger` from `isaac_bringup`).

## General diagnostics

```bash
# Topics
ros2 topic list | grep -E 'isaac|joint|servo|clock|cmd_vel'

# Joint positions
ros2 topic echo /joint_states --once

# Servo health
ros2 topic echo /servo_node/status --once

# TF tree
ros2 run tf2_tools view_frames
```
