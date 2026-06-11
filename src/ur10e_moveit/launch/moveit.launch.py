"""
UR10e Isaac Sim + MoveIt Launch File
=====================================
  Isaac Sim (warehouse.usda)
    └── ur_action_graph (CDN OmniGraph)
         ├── publishes: /isaac_joint_states  (sensor_msgs/JointState)
         └── subscribes: /isaac_joint_commands (sensor_msgs/JointState)

  [This launch file]
    ├── isaac_clock_bridge (isaac_bringup) — monotonic /clock from joint-state stamps
    ├── robot_state_publisher   — URDF + TF
    ├── controller_manager      — JointStateTopicSystem hardware
    ├── joint_state_broadcaster / joint_trajectory_controller / gripper_controller
    ├── move_group + RViz
    └── servo_node (optional, launch_servo:=true)

Usage
─────
  # Terminal 1 — Isaac Sim:
  #   ros2 launch isaac_bringup sim.launch.py
  # Terminal 2:
  source /opt/ros/jazzy/setup.bash
  source install/setup.bash
  ros2 launch ur10e_moveit moveit.launch.py

  # With MoveIt Servo in the same launch:
  ros2 launch ur10e_moveit moveit.launch.py launch_servo:=true
"""

import sys
from pathlib import Path

import yaml
from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    RegisterEventHandler,
    TimerAction,
)
from launch.conditions import IfCondition
from launch.event_handlers import OnProcessStart
from launch.substitutions import (
    Command,
    FindExecutable,
    LaunchConfiguration,
    PathJoinSubstitution,
    PythonExpression,
)
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare

from moveit_configs_utils import MoveItConfigsBuilder

_LAUNCH_DIR = Path(__file__).resolve().parent
if str(_LAUNCH_DIR) not in sys.path:
    sys.path.insert(0, str(_LAUNCH_DIR))
from ros_python_env import ros_python_env


def generate_launch_description():
    _py_env = ros_python_env()

    declared_args = [
        DeclareLaunchArgument(
            "launch_rviz",
            default_value="true",
            description="Launch RViz2 with MoveIt plugin.",
        ),
        DeclareLaunchArgument(
            "launch_servo",
            default_value="false",
            description="Launch MoveIt Servo (real-time jog/Cartesian control).",
        ),
        DeclareLaunchArgument(
            "use_sim_time",
            default_value="true",
            description="Use /clock from Isaac Sim (isaac_clock_bridge). "
            "Keeps TF stamps on the sim clock and avoids jump-back warnings.",
        ),
        DeclareLaunchArgument(
            "rviz_config",
            default_value=str(
                Path(get_package_share_directory("ur10e_moveit")) / "config" / "moveit.rviz"
            ),
            description="RViz config (MoveIt MotionPlanning panel)",
        ),
    ]

    launch_rviz = LaunchConfiguration("launch_rviz")
    launch_servo = LaunchConfiguration("launch_servo")
    use_sim_time = LaunchConfiguration("use_sim_time")
    rviz_config = LaunchConfiguration("rviz_config")
    use_sim_time_true = IfCondition(PythonExpression(["'", use_sim_time, "' == 'true'"]))
    launch_servo_true = IfCondition(PythonExpression(["'", launch_servo, "' == 'true'"]))

    isaac_clock_bridge = Node(
        package="isaac_bringup",
        executable="isaac_clock_bridge",
        name="isaac_clock_bridge",
        output="screen",
        condition=use_sim_time_true,
        parameters=[{"use_sim_time": False}],
        additional_env=_py_env,
    )

    robot_description_content = ParameterValue(
        Command(
            [
                FindExecutable(name="xacro"),
                " ",
                PathJoinSubstitution(
                    [FindPackageShare("ur10e_moveit"), "config", "ur10e_robotiq2f140.urdf.xacro"]
                ),
            ]
        ),
        value_type=str,
    )
    robot_description = {"robot_description": robot_description_content}

    robot_state_pub = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        name="robot_state_publisher",
        output="screen",
        parameters=[
            robot_description,
            {"use_sim_time": use_sim_time},
        ],
    )

    ur10e_controllers = PathJoinSubstitution(
        [FindPackageShare("ur10e_moveit"), "config", "ur10e_controllers.yaml"]
    )

    controller_manager = Node(
        package="controller_manager",
        executable="ros2_control_node",
        name="controller_manager",
        output="screen",
        parameters=[
            robot_description,
            ur10e_controllers,
            {"use_sim_time": use_sim_time},
        ],
    )

    spawn_jsb = RegisterEventHandler(
        OnProcessStart(
            target_action=controller_manager,
            on_start=[
                TimerAction(
                    period=2.5,
                    actions=[
                        Node(
                            package="controller_manager",
                            executable="spawner",
                            name="spawner_joint_state_broadcaster",
                            arguments=[
                                "joint_state_broadcaster",
                                "--controller-manager",
                                "/controller_manager",
                                "--switch-timeout",
                                "30",
                            ],
                            output="screen",
                        ),
                    ],
                )
            ],
        )
    )

    spawn_arm = RegisterEventHandler(
        OnProcessStart(
            target_action=controller_manager,
            on_start=[
                TimerAction(
                    period=3.5,
                    actions=[
                        Node(
                            package="controller_manager",
                            executable="spawner",
                            name="spawner_joint_trajectory_controller",
                            arguments=[
                                "joint_trajectory_controller",
                                "--controller-manager",
                                "/controller_manager",
                                "--switch-timeout",
                                "30",
                            ],
                            output="screen",
                        ),
                        Node(
                            package="controller_manager",
                            executable="spawner",
                            name="spawner_gripper_controller",
                            arguments=[
                                "gripper_controller",
                                "--controller-manager",
                                "/controller_manager",
                                "--switch-timeout",
                                "30",
                            ],
                            output="screen",
                        ),
                    ],
                )
            ],
        )
    )

    pkg_share = Path(get_package_share_directory("ur10e_moveit"))

    moveit_config = (
        MoveItConfigsBuilder(robot_name="ur", package_name="ur_moveit_config")
        .robot_description(str(pkg_share / "config" / "ur10e_robotiq2f140.urdf.xacro"))
        .robot_description_semantic(pkg_share / "config" / "ur10e_robotiq2f140.srdf.xacro")
        .joint_limits(pkg_share / "config" / "joint_limits.yaml")
        .trajectory_execution(pkg_share / "config" / "moveit_controllers.yaml")
        .to_moveit_configs()
    )

    move_group_node = Node(
        package="moveit_ros_move_group",
        executable="move_group",
        output="screen",
        parameters=[
            moveit_config.to_dict(),
            {
                "use_sim_time": use_sim_time,
                "publish_robot_description_semantic": True,
            },
        ],
    )

    rviz_node = Node(
        package="rviz2",
        condition=IfCondition(launch_rviz),
        executable="rviz2",
        name="rviz2_moveit",
        output="log",
        arguments=["-d", rviz_config],
        parameters=[
            moveit_config.robot_description,
            moveit_config.robot_description_semantic,
            moveit_config.robot_description_kinematics,
            moveit_config.planning_pipelines,
            moveit_config.joint_limits,
            {"use_sim_time": use_sim_time},
        ],
    )

    with open(pkg_share / "config" / "ur_servo.yaml") as f:
        servo_yaml = yaml.safe_load(f)
    servo_params = {"moveit_servo": servo_yaml}

    servo_node = Node(
        package="moveit_servo",
        executable="servo_node",
        name="servo_node",
        output="screen",
        condition=launch_servo_true,
        parameters=[
            servo_params,
            {"update_period": 0.01, "planning_group_name": "ur_manipulator"},
            moveit_config.robot_description,
            moveit_config.robot_description_semantic,
            moveit_config.robot_description_kinematics,
            moveit_config.joint_limits,
            {"use_sim_time": use_sim_time},
        ],
    )

    start_moveit = RegisterEventHandler(
        OnProcessStart(
            target_action=robot_state_pub,
            on_start=[
                TimerAction(period=2.0, actions=[move_group_node, rviz_node]),
            ],
        )
    )

    start_servo = RegisterEventHandler(
        OnProcessStart(
            target_action=controller_manager,
            on_start=[
                TimerAction(period=5.0, actions=[servo_node]),
            ],
        )
    )

    return LaunchDescription(
        declared_args
        + [
            isaac_clock_bridge,
            robot_state_pub,
            controller_manager,
            spawn_jsb,
            spawn_arm,
            start_moveit,
            start_servo,
        ]
    )
