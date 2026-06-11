# Nav2 + RViz for iw_hub with Isaac Sim started separately.
#
# Startup order:
#   1. ros2 launch isaac_bringup sim.launch.py  (wait for Play)
#   2. ros2 launch ur10e_moveit moveit.launch.py  (publishes /clock)
#   3. ros2 launch hub_navigation navigation.launch.py

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    LogInfo,
    SetEnvironmentVariable,
    TimerAction,
)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    pkg_share = get_package_share_directory("hub_navigation")
    fastdds_xml = os.path.join(pkg_share, "config", "fastdds.xml")

    use_sim_time = LaunchConfiguration("use_sim_time", default="True")
    map_dir = LaunchConfiguration(
        "map",
        default=os.path.join(pkg_share, "maps", "warehouse_map.yaml"),
    )
    param_dir = LaunchConfiguration(
        "params_file",
        default=os.path.join(pkg_share, "params", "nav2_params.yaml"),
    )
    nav_startup_delay = LaunchConfiguration("nav_startup_delay", default="12.0")

    nav2_bringup_launch_dir = os.path.join(get_package_share_directory("nav2_bringup"), "launch")
    rviz_config_dir = os.path.join(pkg_share, "rviz", "navigation.rviz")

    # /clock is published by isaac_bringup (started via moveit.launch.py or manually).
    laserscan_merger = Node(
        package="isaac_bringup",
        executable="dual_laserscan_merger",
        name="dual_laserscan_merger",
        output="screen",
        parameters=[{"use_sim_time": use_sim_time}],
    )

    rviz = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(nav2_bringup_launch_dir, "rviz_launch.py")),
        launch_arguments={
            "namespace": "",
            "use_namespace": "False",
            "rviz_config": rviz_config_dir,
            "use_sim_time": use_sim_time,
        }.items(),
    )

    nav2_bringup = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(nav2_bringup_launch_dir, "bringup_launch.py")),
        launch_arguments={
            "map": map_dir,
            "use_sim_time": use_sim_time,
            "params_file": param_dir,
        }.items(),
    )

    return LaunchDescription(
        [
            DeclareLaunchArgument("map", default_value=map_dir, description="Full path to map yaml"),
            DeclareLaunchArgument(
                "params_file", default_value=param_dir, description="Full path to Nav2 params yaml"
            ),
            DeclareLaunchArgument(
                "use_sim_time", default_value="True", description="Use Isaac Sim /clock when true"
            ),
            DeclareLaunchArgument(
                "nav_startup_delay",
                default_value="12.0",
                description="Seconds to wait before starting Nav2 (Isaac must be playing)",
            ),
            LogInfo(
                msg=(
                    "hub_navigation: Isaac Sim playing + moveit.launch.py running first. "
                    "Nav2 starts after nav_startup_delay seconds."
                )
            ),
            SetEnvironmentVariable("FASTRTPS_DEFAULT_PROFILES_FILE", fastdds_xml),
            SetEnvironmentVariable("RMW_IMPLEMENTATION", "rmw_fastrtps_cpp"),
            laserscan_merger,
            rviz,
            TimerAction(period=nav_startup_delay, actions=[nav2_bringup]),
        ]
    )
