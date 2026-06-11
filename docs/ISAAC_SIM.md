# Isaac Sim scene

## Scene location

The production scene ships in the **`warehouse_scenes`** ROS package:

```
install/warehouse_scenes/share/warehouse_scenes/scenes/
├── warehouse.usda          # Main scene (UR10e + iw_hub + warehouse)
├── command.txt             # Actor SDG character commands
└── assets/                 # Local USD sublayers and scripts
    ├── big_wh.usd
    ├── Conveyors/
    └── omni_anim_people_scripts/
```

Launch via ROS (recommended — resolves paths automatically):

```bash
ros2 launch isaac_bringup sim.launch.py
```

Override scene or Isaac install path:

```bash
ros2 launch isaac_bringup sim.launch.py install_path:=/path/to/isaac-sim
ros2 launch isaac_bringup sim.launch.py scene:=/path/to/custom.usda
```

## Scene contents

| Prim | CDN asset | Purpose |
|------|-----------|---------|
| `World/iw_hub_ROS` | `iw_hub_ROS.usd` | Mobile base, lidar, cameras, `/cmd_vel` diff drive |
| `World/ur10e_robotiq2f_140_ROS` | `ur10e_robotiq2f-140_ROS.usd` | UR10e + Robotiq, OmniGraph arm bridge |

The arm is mounted on the iw_hub lift platform and shares the **iw_hub articulation root** for command routing.

CDN references inside `warehouse.usda` point to Isaac 5.1 assets on NVIDIA Omniverse servers. Local assets use **relative paths** under `./assets/`.

## Critical USD overrides

These overrides fix integration issues discovered during development. **Do not remove** unless you understand the regression.

### 1. Arm articulation target (`ur_action_graph`)

The CDN asset targets `root_joint`, which is invalid after welding the arm onto the lift.

```usda
over "ur_action_graph" {
    over "articulation_controller" {
        prepend token[] inputs:jointNames.connect = </.../ros2_subscribe_joint_state.outputs:jointNames>
        rel inputs:targetPrim = </World/iw_hub_ROS>
    }
}
```

- **`jointNames`** — dynamic list from the ROS subscribe node (6 arm joints + `finger_joint`)
- **`targetPrim`** — merged articulation on `iw_hub_ROS` (not the detached arm root)

Without this, Isaac logs `SingleArticulation(root_joint)` errors and ignores `/isaac_joint_commands`.

### 2. Mobile base differential drive (`differential_drive`)

```usda
over "differential_controller_01" {
    # execIn must come from ros2_subscribe_twist, NOT on_playback_tick
    prepend uint inputs:execIn.connect = </World/iw_hub_ROS/differential_drive/ros2_subscribe_twist.outputs:execOut>
}
```

The `articulation_controller_01` tick wiring was removed — that pin does not exist on the diff-drive graph.

### 3. Arm–lift weld

`AssemblerFixedJoint` connects `iw_hub_ROS/lift` to the UR `base_link`. The arm moves with the base.

### 4. Character behavior scripts

Character prims reference `./assets/omni_anim_people_scripts/character_behavior.py` (bundled locally). No machine-specific paths.

## OmniGraph data flow (arm)

```
on_playback_tick
       │
       ▼
ros2_subscribe_joint_state  ◄──  /isaac_joint_commands  (sensor_msgs/JointState)
       │
       ▼
articulation_controller  ──►  iw_hub_ROS articulation (arm + gripper joints)
       ▲
ros2_publish_joint_state  ──►  /isaac_joint_states
```

## OmniGraph data flow (base)

```
ros2_subscribe_twist  ◄──  /cmd_vel  (geometry_msgs/Twist)
       │
       ▼
differential_controller_01  ──►  wheel joints on iw_hub
```

## Actor SDG / navmesh

`sim.launch.py` enables `bake_navmesh_on_start:=true` by default. Actor SDG **Generate Random Commands** requires a baked navmesh.

`command.txt` beside `warehouse.usda` is set automatically by `open_isaacsim_stage.py`. Disable auto-bake:

```bash
ros2 launch isaac_bringup sim.launch.py bake_navmesh_on_start:=false
```

## Testing base motion

```bash
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist \
  "{linear: {x: 0.3, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}" -r 10
```

## Testing arm bridge (without MoveIt)

```bash
ros2 topic echo /isaac_joint_states
ros2 topic echo /isaac_joint_commands
```

## Editing the scene

1. Edit source at `src/warehouse_scenes/scenes/warehouse.usda`.
2. Rebuild: `colcon build --packages-select warehouse_scenes --symlink-install`
3. **File → New → Open** in Isaac (full reload). Layer-only reload may leave stale OmniGraph connections.
4. Avoid blind **Save** from Isaac — re-saves can reintroduce broken graph overrides from the CDN parent.

## Isaac joint limits vs ROS

Isaac USD may define per-joint `physics:lowerLimit` / `physics:upperLimit`. ROS/MoveIt uses **`ur10e_joint_limits.yaml`** (±363°, 191°/s from teach pendant).

## Simulation time

The scene does not publish `/clock` directly. **`isaac_bringup`** provides `isaac_clock_bridge`, started by `moveit.launch.py`, which derives monotonic sim time from `/isaac_joint_states` stamps.
