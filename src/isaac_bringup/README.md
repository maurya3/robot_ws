# isaac_bringup

Launch Isaac Sim from ROS 2 and run sim bridge nodes.

## Launch

```bash
ros2 launch isaac_bringup sim.launch.py
```

Opens `warehouse.usda` from the `warehouse_scenes` package.

## Nodes

| Executable | Purpose |
|------------|---------|
| `run_isaacsim` | Spawn Isaac Sim (internal, used by launch) |
| `isaac_clock_bridge` | Publish `/clock` from `/isaac_joint_states` |
| `dual_laserscan_merger` | Merge front + rear lidar → `/scan` |

`isaac_clock_bridge` is started automatically by `ur10e_moveit moveit.launch.py`.
`dual_laserscan_merger` is started by `hub_navigation navigation.launch.py`.
