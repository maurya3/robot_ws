from glob import glob
import os

from setuptools import find_packages, setup

package_name = "isaac_bringup"

setup(
    name=package_name,
    version="0.3.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", [f"resource/{package_name}"]),
        (f"share/{package_name}", ["package.xml"]),
        (os.path.join("share", package_name, "launch"), glob("launch/*.py")),
        (os.path.join("share", package_name, "scripts"), ["scripts/open_isaacsim_stage.py"]),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="user",
    maintainer_email="user@example.com",
    description="Isaac Sim ROS 2 bringup and sim bridges",
    license="Apache-2.0",
    entry_points={
        "console_scripts": [
            "run_isaacsim = isaac_bringup.run_isaacsim:main",
            "isaac_clock_bridge = isaac_bringup.isaac_clock_bridge:main",
            "dual_laserscan_merger = isaac_bringup.dual_laserscan_merger:main",
        ],
    },
)
