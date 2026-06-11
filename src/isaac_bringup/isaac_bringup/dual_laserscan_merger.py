#!/usr/bin/env python3
"""Merge iw_hub front + rear 2D lidars into one 360° LaserScan in base_link for AMCL."""

from __future__ import annotations

import math
from typing import Optional, Tuple

import numpy as np
import rclpy
from rclpy.duration import Duration
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.time import Time
from sensor_msgs.msg import LaserScan
from tf2_ros import Buffer, TransformException, TransformListener


def _yaw_from_quat(x: float, y: float, z: float, w: float) -> float:
    return math.atan2(2.0 * (w * z + x * y), 1.0 - 2.0 * (y * y + z * z))


class DualLaserScanMerger(Node):
    def __init__(self) -> None:
        super().__init__("dual_laserscan_merger")
        self.declare_parameter("output_frame", "base_link")
        self.declare_parameter("output_topic", "/scan")
        self.declare_parameter("front_topic", "/front_2d_lidar/scan")
        self.declare_parameter("back_topic", "/back_2d_lidar/scan")
        self.declare_parameter("num_bins", 720)
        self.declare_parameter("max_scan_age", 0.35)

        self._out_frame = self.get_parameter("output_frame").get_parameter_value().string_value
        self._num_bins = self.get_parameter("num_bins").get_parameter_value().integer_value
        self._max_age = self.get_parameter("max_scan_age").get_parameter_value().double_value

        self._tf_buffer = Buffer(cache_time=Duration(seconds=10.0))
        self._tf_listener = TransformListener(self._tf_buffer, self)
        self._front: Optional[LaserScan] = None
        self._back: Optional[LaserScan] = None

        out_topic = self.get_parameter("output_topic").get_parameter_value().string_value
        self._pub = self.create_publisher(LaserScan, out_topic, qos_profile_sensor_data)
        self.create_subscription(
            LaserScan,
            self.get_parameter("front_topic").get_parameter_value().string_value,
            self._on_front,
            qos_profile_sensor_data,
        )
        self.create_subscription(
            LaserScan,
            self.get_parameter("back_topic").get_parameter_value().string_value,
            self._on_back,
            qos_profile_sensor_data,
        )
        self.get_logger().info(
            f"Merging lidars -> {out_topic} in frame {self._out_frame} ({self._num_bins} bins)"
        )

    def _on_front(self, msg: LaserScan) -> None:
        self._front = msg
        self._try_publish()

    def _on_back(self, msg: LaserScan) -> None:
        self._back = msg
        self._try_publish()

    def _lookup_tf(self, scan: LaserScan) -> Optional[Tuple[float, float, float]]:
        try:
            tf = self._tf_buffer.lookup_transform(
                self._out_frame,
                scan.header.frame_id,
                Time.from_msg(scan.header.stamp),
                timeout=Duration(seconds=0.15),
            )
            t = tf.transform.translation
            q = tf.transform.rotation
            return t.x, t.y, _yaw_from_quat(q.x, q.y, q.z, q.w)
        except TransformException as exc:
            self.get_logger().warn(
                f"TF {scan.header.frame_id} -> {self._out_frame}: {exc}",
                throttle_duration_sec=5.0,
            )
            return None

    def _accumulate_scan(
        self,
        scan: LaserScan,
        ranges_out: np.ndarray,
        tx: float,
        ty: float,
        yaw: float,
    ) -> None:
        n = len(scan.ranges)
        if n == 0:
            return
        angles = scan.angle_min + np.arange(n, dtype=np.float64) * scan.angle_increment
        r = np.asarray(scan.ranges, dtype=np.float64)
        mask = np.isfinite(r) & (r >= scan.range_min) & (r <= scan.range_max)
        if not np.any(mask):
            return

        angles = angles[mask]
        r = r[mask]
        lx = r * np.cos(angles)
        ly = r * np.sin(angles)
        c, s = math.cos(yaw), math.sin(yaw)
        wx = c * lx - s * ly + tx
        wy = s * lx + c * ly + ty
        bin_angles = np.arctan2(wy, wx)
        bin_idx = ((bin_angles + math.pi) / (2.0 * math.pi) * self._num_bins).astype(np.int32)
        bin_idx = np.clip(bin_idx, 0, self._num_bins - 1)
        dist = np.hypot(wx, wy)
        for i, b in enumerate(bin_idx):
            if dist[i] < ranges_out[b]:
                ranges_out[b] = dist[i]

    def _try_publish(self) -> None:
        if self._front is None or self._back is None:
            return

        now = self.get_clock().now()
        for scan in (self._front, self._back):
            age = (now - Time.from_msg(scan.header.stamp)).nanoseconds * 1e-9
            if age > self._max_age:
                return

        tf_f = self._lookup_tf(self._front)
        tf_b = self._lookup_tf(self._back)
        if tf_f is None or tf_b is None:
            return

        ranges_out = np.full(self._num_bins, float("inf"), dtype=np.float64)
        self._accumulate_scan(self._front, ranges_out, *tf_f)
        self._accumulate_scan(self._back, ranges_out, *tf_b)

        out = LaserScan()
        out.header.stamp = self._front.header.stamp
        out.header.frame_id = self._out_frame
        out.angle_min = -math.pi
        out.angle_max = math.pi
        out.angle_increment = 2.0 * math.pi / self._num_bins
        out.time_increment = 0.0
        out.scan_time = max(self._front.scan_time, self._back.scan_time)
        out.range_min = min(self._front.range_min, self._back.range_min)
        out.range_max = max(self._front.range_max, self._back.range_max)
        out.ranges = ranges_out.tolist()
        self._pub.publish(out)


def main() -> None:
    rclpy.init()
    node = DualLaserScanMerger()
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
