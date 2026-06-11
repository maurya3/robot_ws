"""
Launch Isaac Sim with the warehouse scene (UR10e + iw_hub mobile base).

Usage
-----
  ros2 launch isaac_bringup sim.launch.py

  # Custom scene or Isaac install path:
  ros2 launch isaac_bringup sim.launch.py scene:=/path/to/scene.usda
  ros2 launch isaac_bringup sim.launch.py install_path:=/path/to/isaac-sim
"""

import os
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def _default_scene_path() -> str:
    scenes_share = get_package_share_directory("warehouse_scenes")
    return os.path.join(scenes_share, "scenes", "warehouse.usda")


def generate_launch_description():
    return LaunchDescription(
        [
            DeclareLaunchArgument(
                "version",
                default_value="5.1.0",
                description="Isaac Sim version (used when install_path is empty)",
            ),
            DeclareLaunchArgument(
                "install_path",
                default_value=str(Path.home() / "isaac-sim"),
                description="Isaac Sim installation root (default: ~/isaac-sim)",
            ),
            DeclareLaunchArgument(
                "scene",
                default_value=_default_scene_path(),
                description="USD stage to open on startup",
            ),
            DeclareLaunchArgument(
                "play_sim_on_start",
                default_value="true",
                description="Press Play automatically after the stage loads",
            ),
            DeclareLaunchArgument(
                "bake_navmesh_on_start",
                default_value="true",
                description="Bake navmesh after load (required for Actor SDG)",
            ),
            DeclareLaunchArgument(
                "dds_type",
                default_value="",
                description='ROS middleware: "fastdds", "cyclonedds", "zenoh", or empty',
            ),
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(
                    os.path.join(
                        get_package_share_directory("isaac_bringup"),
                        "launch",
                        "run_isaacsim.launch.py",
                    )
                ),
                launch_arguments={
                    "version": LaunchConfiguration("version"),
                    "install_path": LaunchConfiguration("install_path"),
                    "gui": LaunchConfiguration("scene"),
                    "play_sim_on_start": LaunchConfiguration("play_sim_on_start"),
                    "bake_navmesh_on_start": LaunchConfiguration("bake_navmesh_on_start"),
                    "dds_type": LaunchConfiguration("dds_type"),
                    "ros_distro": "jazzy",
                }.items(),
            ),
        ]
    )
