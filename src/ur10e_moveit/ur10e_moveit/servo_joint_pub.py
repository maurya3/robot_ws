#!/usr/bin/env python3
"""
Publish JointJog commands to MoveIt Servo with correct /clock timestamps.

Use joint jog to escape UR wrist singularity (wrist_2_joint ≈ 0) before
Cartesian twist servoing:

  ros2 service call /servo_node/switch_command_type \\
      moveit_msgs/srv/ServoCommandType "{command_type: 0}"

  ros2 run ur10e_moveit servo_joint_pub --ros-args \\
      -p joint_name:=wrist_2_joint -p velocity:=0.3
"""

import rclpy
from rclpy.node import Node
from control_msgs.msg import JointJog


class ServoJointPub(Node):
    def __init__(self) -> None:
        super().__init__("servo_joint_pub")
        self.declare_parameter("topic", "/servo_node/delta_joint_cmds")
        self.declare_parameter("frame_id", "tool0")
        self.declare_parameter("rate", 20.0)
        self.declare_parameter("joint_name", "wrist_2_joint")
        self.declare_parameter("velocity", 0.3)

        topic = self.get_parameter("topic").get_parameter_value().string_value
        rate = self.get_parameter("rate").get_parameter_value().double_value
        self._pub = self.create_publisher(JointJog, topic, 10)
        self._timer = self.create_timer(1.0 / rate, self._publish)
        self.get_logger().info(f"Publishing JointJog to {topic} at {rate} Hz")

    def _publish(self) -> None:
        joint_name = self.get_parameter("joint_name").get_parameter_value().string_value
        velocity = self.get_parameter("velocity").get_parameter_value().double_value

        msg = JointJog()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = self.get_parameter("frame_id").get_parameter_value().string_value
        msg.joint_names = [joint_name]
        msg.velocities = [velocity]
        self._pub.publish(msg)


def main() -> None:
    rclpy.init()
    node = ServoJointPub()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
