"""
MoveIt Servo for UR10e + Robotiq 2F-140 in Isaac Sim
=====================================================
Run AFTER the main stack is up and controllers are active:

  # Terminal 1: Isaac Sim playing warehouse.usda (isaac_bringup sim.launch.py)
  # Terminal 2:
  ros2 launch ur10e_moveit moveit.launch.py
  # Terminal 3:
  ros2 launch ur10e_moveit ur10e_servo.launch.py

Servo publishes JointTrajectory msgs to
/joint_trajectory_controller/joint_trajectory, which ros2_control forwards to
Isaac Sim via /isaac_joint_commands.

Usage
─────
  # 1. Select command type (TWIST = 1, JOINT_JOG = 0, POSE = 2):
  ros2 service call /servo_node/switch_command_type \
      moveit_msgs/srv/ServoCommandType "{command_type: 1}"

  # 2a. If you see "Very close to a singularity", the arm is likely at wrist_2≈0.
  #     Switch to joint jog and nudge wrist_2 away first:
  ros2 service call /servo_node/switch_command_type \\
      moveit_msgs/srv/ServoCommandType "{command_type: 0}"
  ros2 run ur10e_moveit servo_joint_pub --ros-args \\
      -p joint_name:=wrist_2_joint -p velocity:=0.3

  # 2b. If you see "Joint position limit reached on wrist_1_joint", the arm has
  #     wound up (large joint angles). Jog back or use the opposite twist sign:
  ros2 run ur10e_moveit servo_joint_pub --ros-args \\
      -p joint_name:=wrist_1_joint -p velocity:=-0.3

  # 2c. Cartesian twist (frame_id defaults to tool0):
  ros2 service call /servo_node/switch_command_type \\
      moveit_msgs/srv/ServoCommandType "{command_type: 1}"
  ros2 run ur10e_moveit servo_twist_pub --ros-args -p linear_z:=0.05
"""

from pathlib import Path

import yaml
from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

from moveit_configs_utils import MoveItConfigsBuilder


def generate_launch_description():
    declared_args = [
        DeclareLaunchArgument(
            "use_sim_time",
            default_value="true",
            description="Use /clock from Isaac Sim (isaac_clock_bridge in main launch).",
        ),
    ]
    use_sim_time = LaunchConfiguration("use_sim_time")

    pkg_share = Path(get_package_share_directory("ur10e_moveit"))

    moveit_config = (
        MoveItConfigsBuilder(robot_name="ur", package_name="ur_moveit_config")
        .robot_description(str(pkg_share / "config" / "ur10e_robotiq2f140.urdf.xacro"))
        .robot_description_semantic(str(pkg_share / "config" / "ur10e_robotiq2f140.srdf.xacro"))
        .joint_limits(str(pkg_share / "config" / "joint_limits.yaml"))
        .to_moveit_configs()
    )

    with open(pkg_share / "config" / "ur_servo.yaml") as f:
        servo_yaml = yaml.safe_load(f)
    servo_params = {"moveit_servo": servo_yaml}

    servo_node = Node(
        package="moveit_servo",
        executable="servo_node",
        name="servo_node",
        output="screen",
        parameters=[
            servo_params,
            # Required by AccelerationLimitedPlugin (must match publish_period in ur_servo.yaml).
            {"update_period": 0.01, "planning_group_name": "ur_manipulator"},
            moveit_config.robot_description,
            moveit_config.robot_description_semantic,
            moveit_config.robot_description_kinematics,
            moveit_config.joint_limits,
            {"use_sim_time": use_sim_time},
        ],
    )

    return LaunchDescription(declared_args + [servo_node])
