from glob import glob

from setuptools import find_packages, setup

package_name = "ur10e_moveit"

setup(
    name=package_name,
    version="0.2.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", [f"resource/{package_name}"]),
        (f"share/{package_name}", ["package.xml"]),
        (f"share/{package_name}/launch", glob("launch/*.py")),
        (
            f"share/{package_name}/config",
            glob("config/*.yaml") + glob("config/*.xacro") + glob("config/*.rviz"),
        ),
        (f"share/{package_name}/config/urdf", glob("config/urdf/*.urdf")),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="user",
    maintainer_email="user@example.com",
    description="UR10e MoveIt stack for Isaac Sim",
    license="BSD-3-Clause",
    entry_points={
        "console_scripts": [
            "servo_twist_pub = ur10e_moveit.servo_twist_pub:main",
            "servo_joint_pub = ur10e_moveit.servo_joint_pub:main",
        ],
    },
)
