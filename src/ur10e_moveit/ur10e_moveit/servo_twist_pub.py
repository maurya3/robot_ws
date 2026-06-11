#!/usr/bin/env python3
"""
Publish TwistStamped commands to MoveIt Servo with correct /clock timestamps.

ros2 topic pub sends header.stamp = 0, which MoveIt Servo ignores when
use_sim_time is true. Use this node instead:

  ros2 run ur10e_moveit servo_twist_pub --ros-args -p linear_z:=0.05
"""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import TwistStamped


class ServoTwistPub(Node):
    def __init__(self) -> None:
        super().__init__("servo_twist_pub")
        self.declare_parameter("topic", "/servo_node/delta_twist_cmds")
        self.declare_parameter("frame_id", "tool0")
        self.declare_parameter("rate", 20.0)
        self.declare_parameter("linear_x", 0.0)
        self.declare_parameter("linear_y", 0.0)
        self.declare_parameter("linear_z", 0.05)
        self.declare_parameter("angular_x", 0.0)
        self.declare_parameter("angular_y", 0.0)
        self.declare_parameter("angular_z", 0.0)

        topic = self.get_parameter("topic").get_parameter_value().string_value
        rate = self.get_parameter("rate").get_parameter_value().double_value
        self._pub = self.create_publisher(TwistStamped, topic, 10)
        self._timer = self.create_timer(1.0 / rate, self._publish)
        self.get_logger().info(f"Publishing TwistStamped to {topic} at {rate} Hz")

    def _publish(self) -> None:
        msg = TwistStamped()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = self.get_parameter("frame_id").get_parameter_value().string_value
        msg.twist.linear.x = self.get_parameter("linear_x").get_parameter_value().double_value
        msg.twist.linear.y = self.get_parameter("linear_y").get_parameter_value().double_value
        msg.twist.linear.z = self.get_parameter("linear_z").get_parameter_value().double_value
        msg.twist.angular.x = self.get_parameter("angular_x").get_parameter_value().double_value
        msg.twist.angular.y = self.get_parameter("angular_y").get_parameter_value().double_value
        msg.twist.angular.z = self.get_parameter("angular_z").get_parameter_value().double_value
        self._pub.publish(msg)


def main() -> None:
    rclpy.init()
    node = ServoTwistPub()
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
