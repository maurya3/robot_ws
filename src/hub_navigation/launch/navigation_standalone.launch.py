# Nav2 without Isaac-specific bridge nodes (sim already running).

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    pkg_share = get_package_share_directory("hub_navigation")

    use_sim_time = LaunchConfiguration("use_sim_time", default="True")
    map_dir = LaunchConfiguration(
        "map",
        default=os.path.join(pkg_share, "maps", "warehouse_map.yaml"),
    )
    param_dir = LaunchConfiguration(
        "params_file",
        default=os.path.join(pkg_share, "params", "nav2_params.yaml"),
    )

    nav2_bringup_launch_dir = os.path.join(get_package_share_directory("nav2_bringup"), "launch")
    rviz_config_dir = os.path.join(pkg_share, "rviz", "navigation.rviz")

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
            DeclareLaunchArgument("map", default_value=map_dir),
            DeclareLaunchArgument("params_file", default_value=param_dir),
            DeclareLaunchArgument("use_sim_time", default_value="True"),
            rviz,
            nav2_bringup,
        ]
    )
