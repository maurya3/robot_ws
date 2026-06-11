# Setup and build

## Requirements

### Software

| Component | Version / notes |
|-----------|-----------------|
| Ubuntu | 24.04 (Noble) recommended |
| ROS 2 | **Jazzy** |
| Isaac Sim | **5.1** (matches CDN asset paths in scene) |
| Python | **3.12** (system) for ROS nodes |

### ROS 2 packages (apt)

```bash
sudo apt update
sudo apt install -y \
  ros-jazzy-desktop \
  ros-jazzy-moveit \
  ros-jazzy-moveit-servo \
  ros-jazzy-navigation2 \
  ros-jazzy-nav2-bringup \
  ros-jazzy-ur-description \
  ros-jazzy-ur-moveit-config \
  ros-jazzy-joint-state-topic-hardware-interface \
  ros-jazzy-joint-trajectory-controller \
  ros-jazzy-position-controllers \
  ros-jazzy-ros2-control \
  ros-jazzy-controller-manager \
  ros-jazzy-robot-state-publisher \
  ros-jazzy-xacro
```

### Workspace packages (built from source)

All packages live directly under `src/`:

| Package | Purpose |
|---------|---------|
| `isaac_bringup` | Launch Isaac Sim, sim clock, lidar merger |
| `ur10e_moveit` | MoveIt + ros2_control |
| `hub_navigation` | Nav2 |
| `warehouse_scenes` | USD scene and local assets |
| `robotiq_gripper` | Gripper URDF |

## Build

**Important:** Deactivate conda before building. Conda’s Python 3.11 breaks `rclpy` when mixed with Jazzy’s 3.12.

```bash
conda deactivate
unset PYTHONPATH CONDA_PREFIX

source /opt/ros/jazzy/setup.bash
cd robot_ws
colcon build --symlink-install
source install/setup.bash
```

Rebuild a single package after changes:

```bash
colcon build --packages-select ur10e_moveit --symlink-install
source install/setup.bash
```

## Environment: conda vs ROS

If you use Isaac Lab / conda for Isaac Sim, keep **two terminals**:

| Terminal | Environment | Purpose |
|----------|-------------|---------|
| Isaac Sim | conda / Isaac | Simulation |
| ROS 2 | `conda deactivate` + ROS setup | Launch, MoveIt, Nav2 |

The MoveIt launch applies `ros_python_env.py` to strip conda from `PATH` and `PYTHONPATH` for `isaac_clock_bridge`.

## Verify installation

```bash
source /opt/ros/jazzy/setup.bash
source install/setup.bash

# All five workspace packages
ros2 pkg list | grep -E 'isaac_bringup|ur10e_moveit|hub_navigation|warehouse_scenes|robotiq_gripper'

# URDF expands without errors
xacro $(ros2 pkg prefix ur10e_moveit)/share/ur10e_moveit/config/ur10e_robotiq2f140.urdf.xacro | head -20

# Scene installed
ls $(ros2 pkg prefix warehouse_scenes)/share/warehouse_scenes/scenes/warehouse.usda
```

## First run checklist

### Isaac Sim

- [ ] `ros2 launch isaac_bringup sim.launch.py`
- [ ] Scene opens and Play starts automatically
- [ ] `ros2 topic hz /isaac_joint_states` shows ~60 Hz

### MoveIt

- [ ] `ros2 launch ur10e_moveit moveit.launch.py`
- [ ] `ros2 control list_controllers` — all active
- [ ] RViz robot tracks sim
- [ ] Plan & execute in RViz (`ur_manipulator`)

### Navigation (optional)

- [ ] MoveIt stack running (for `/clock`)
- [ ] `ros2 launch hub_navigation navigation.launch.py`
- [ ] `ros2 topic hz /scan`
- [ ] 2D Pose Estimate in RViz, then Nav2 goal

## Isaac Sim install path

Default: `~/isaac-sim`. Override:

```bash
ros2 launch isaac_bringup sim.launch.py install_path:=/your/isaac-sim
```
