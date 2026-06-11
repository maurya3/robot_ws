# ur10e_moveit

UR10e + Robotiq 2F-140 MoveIt and ros2_control configuration for Isaac Sim.

## Launch

```bash
source /opt/ros/jazzy/setup.bash
source install/setup.bash

# Isaac Sim must be playing (see isaac_bringup)
ros2 launch ur10e_moveit moveit.launch.py
ros2 launch ur10e_moveit servo.launch.py
```

## Helper nodes

| Command | Purpose |
|---------|---------|
| `ros2 run ur10e_moveit servo_twist_pub` | Cartesian jog (sim-time stamped) |
| `ros2 run ur10e_moveit servo_joint_pub` | Joint jog |

Sim clock and lidar merger live in `isaac_bringup`.
