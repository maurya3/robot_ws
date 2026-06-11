"""Environment overrides so ROS 2 Jazzy Python nodes use system Python 3.12.

When a conda env (e.g. env_isaaclab) is active, console_scripts pick up conda's
Python 3.11 and rclpy fails to import. Pass this dict as Node(additional_env=...).
"""

import os

_ROS_PYTHONPATH = "/opt/ros/jazzy/lib/python3.12/site-packages"
_ROS_BIN = "/opt/ros/jazzy/bin"


def _is_conda_path(path: str) -> bool:
    lowered = path.lower()
    return "conda" in lowered or "miniconda" in lowered


def _filtered_path_list(env_var: str, prepend: list[str]) -> list[str]:
    seen: set[str] = set()
    ordered: list[str] = []
    for part in prepend + os.environ.get(env_var, "").split(":"):
        if not part or part in seen or _is_conda_path(part):
            continue
        seen.add(part)
        ordered.append(part)
    return ordered


def ros_python_env() -> dict[str, str]:
    env = {
        "CONDA_PREFIX": "",
        "CONDA_DEFAULT_ENV": "",
        "CONDA_SHLVL": "0",
        "PYTHONNOUSERSITE": "1",
        "PATH": ":".join(_filtered_path_list("PATH", [_ROS_BIN, "/usr/bin", "/bin"])),
        "PYTHONPATH": ":".join(
            _filtered_path_list("PYTHONPATH", [_ROS_PYTHONPATH])
        ),
    }
    for key in ("AMENT_PREFIX_PATH", "CMAKE_PREFIX_PATH", "LD_LIBRARY_PATH"):
        value = os.environ.get(key)
        if value:
            env[key] = value
    return env
