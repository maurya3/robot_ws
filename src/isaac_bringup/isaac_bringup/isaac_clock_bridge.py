#!/usr/bin/env python3
"""
Publish monotonically increasing /clock from Isaac Sim /isaac_joint_states stamps.

Isaac's ROS2PublishClock OmniGraph may not run in every scene composition.
ros2_control with use_sim_time:=true needs /clock to advance before controllers
can activate. This node bridges sim time from the joint-state stream.

Non-monotonic stamps (sim reset, pause/resume) are ignored so TF buffers do not
see "jump back in time" and RViz does not enter a reset/crash loop.
"""

import rclpy
from builtin_interfaces.msg import Time
from rclpy.node import Node
from rclpy.qos import QoSHistoryPolicy, QoSProfile, QoSReliabilityPolicy
from nav_msgs.msg import Odometry
from rosgraph_msgs.msg import Clock
from sensor_msgs.msg import JointState


def _stamp_less(a, b) -> bool:
    if a.sec != b.sec:
        return a.sec < b.sec
    return a.nanosec < b.nanosec


class IsaacClockBridge(Node):
    def __init__(self) -> None:
        super().__init__("isaac_clock_bridge")
        self.declare_parameter("isaac_joint_states_topic", "/isaac_joint_states")
        self.declare_parameter("odom_topic", "/chassis/odom")
        self.declare_parameter("clock_topic", "/clock")

        js_topic = self.get_parameter("isaac_joint_states_topic").get_parameter_value().string_value
        odom_topic = self.get_parameter("odom_topic").get_parameter_value().string_value
        clock_topic = self.get_parameter("clock_topic").get_parameter_value().string_value

        qos = QoSProfile(
            reliability=QoSReliabilityPolicy.BEST_EFFORT,
            history=QoSHistoryPolicy.KEEP_LAST,
            depth=10,
        )
        self._clock_pub = self.create_publisher(Clock, clock_topic, 10)
        self.create_subscription(JointState, js_topic, self._on_joint_state, qos)
        self.create_subscription(Odometry, odom_topic, self._on_odom, qos)
        self._last_stamp = None
        self.get_logger().info(
            f"Bridging {js_topic} and {odom_topic} header stamps -> {clock_topic} (monotonic)"
        )

    def _publish_stamp(self, stamp: Time) -> None:
        if stamp.sec == 0 and stamp.nanosec == 0:
            return
        if self._last_stamp is not None and _stamp_less(stamp, self._last_stamp):
            return

        self._last_stamp = stamp
        clock = Clock()
        clock.clock = stamp
        self._clock_pub.publish(clock)

    def _on_joint_state(self, msg: JointState) -> None:
        self._publish_stamp(msg.header.stamp)

    def _on_odom(self, msg: Odometry) -> None:
        self._publish_stamp(msg.header.stamp)


def main() -> None:
    rclpy.init()
    node = IsaacClockBridge()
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
