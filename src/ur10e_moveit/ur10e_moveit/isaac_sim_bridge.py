#!/usr/bin/env python3
"""
Isaac Sim ↔ ros2_control/MoveIt bridge for UR10e
=================================================

Data flow
─────────
  Isaac Sim (OmniGraph)          This node              ros2_control / MoveIt
  ─────────────────────────────────────────────────────────────────────────────
  isaac_joint_states (pub) ──►  relay  ──────────────►  /joint_states
                                                          robot_state_publisher
                                                          MoveIt planning scene
  isaac_joint_commands (sub) ◄── forward ◄────────────  /joint_trajectory_controller/state
                                                          (desired positions at each tick)

The isaac_joint_states topic is published by the ur_action_graph inside
Isaac Sim's OmniGraph (via ros2_publish_joint_state node in the CDN
ur10e_robotiq2f-140_ROS.usd payload).

The isaac_joint_commands topic is read by ros2_subscribe_joint_state in
the same graph, which passes position/velocity/effort commands to the
IsaacArticulationController.

Usage
─────
  ros2 run ur10e_moveit isaac_sim_bridge

Parameters (set via --ros-args -p name:=value)
───────────────────────────────────────────────
  isaac_js_topic        [isaac_joint_states]  - Isaac Sim state input
  ros_js_topic          [/joint_states]       - ROS2 joint state output
  controller_state_topic [/joint_trajectory_controller/state]
  isaac_cmd_topic       [isaac_joint_commands] - Isaac Sim command output
"""

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSHistoryPolicy

from control_msgs.msg import JointTrajectoryControllerState
from sensor_msgs.msg import JointState


# Arm joint names in the order Isaac Sim's ur_action_graph uses
ARM_JOINTS = [
    "shoulder_pan_joint",
    "shoulder_lift_joint",
    "elbow_joint",
    "wrist_1_joint",
    "wrist_2_joint",
    "wrist_3_joint",
]

BEST_EFFORT_QOS = QoSProfile(
    reliability=QoSReliabilityPolicy.BEST_EFFORT,
    history=QoSHistoryPolicy.KEEP_LAST,
    depth=1,
)


class IsaacSimBridge(Node):
    """Bridges Isaac Sim OmniGraph topics to ros2_control/MoveIt topics."""

    def __init__(self):
        super().__init__("isaac_sim_bridge")

        # ── Parameters ────────────────────────────────────────────────────
        self.declare_parameter("isaac_js_topic", "isaac_joint_states")
        self.declare_parameter("ros_js_topic", "/joint_states")
        self.declare_parameter(
            "controller_state_topic", "/joint_trajectory_controller/state"
        )
        self.declare_parameter("isaac_cmd_topic", "isaac_joint_commands")

        isaac_js     = self.get_parameter("isaac_js_topic").value
        ros_js       = self.get_parameter("ros_js_topic").value
        ctrl_state   = self.get_parameter("controller_state_topic").value
        isaac_cmd    = self.get_parameter("isaac_cmd_topic").value

        # ── State relay: Isaac Sim → /joint_states ─────────────────────────
        self._pub_js = self.create_publisher(JointState, ros_js, 10)
        self._sub_isaac_js = self.create_subscription(
            JointState, isaac_js, self._on_isaac_joint_states, BEST_EFFORT_QOS
        )

        # ── Command forwarding: joint_trajectory_controller → Isaac Sim ────
        self._pub_isaac_cmd = self.create_publisher(
            JointState, isaac_cmd, BEST_EFFORT_QOS
        )
        self._sub_ctrl = self.create_subscription(
            JointTrajectoryControllerState,
            ctrl_state,
            self._on_controller_state,
            BEST_EFFORT_QOS,
        )

        self.get_logger().info(
            f"\n  Isaac Sim bridge started:\n"
            f"  {isaac_js:40s} ──► {ros_js}\n"
            f"  {ctrl_state:40s} ──► {isaac_cmd}"
        )

    # ── Callbacks ──────────────────────────────────────────────────────────

    def _on_isaac_joint_states(self, msg: JointState) -> None:
        """Forward Isaac Sim's joint state directly to /joint_states.

        robot_state_publisher and MoveIt both subscribe to /joint_states, so
        they will reflect the actual simulation state rather than the commanded
        state from the mock hardware interface.
        """
        self._pub_js.publish(msg)

    def _on_controller_state(self, msg: JointTrajectoryControllerState) -> None:
        """Forward the controller's desired setpoint to Isaac Sim.

        joint_trajectory_controller publishes its per-tick interpolated target
        on the 'state' topic.  In ROS2 Iron / Jazzy the setpoint field is
        called 'reference'; older distributions use 'desired'.  We try both.
        """
        # In ROS2 Iron/Jazzy: JointTrajectoryControllerState.reference
        # In older distros:   JointTrajectoryControllerState.desired
        desired = msg.reference if hasattr(msg, "reference") else msg.desired

        if not desired.positions:
            # Fallback for older message format
            if hasattr(msg, "desired") and msg.desired.positions:
                desired = msg.desired
            else:
                return

        cmd = JointState()
        cmd.header.stamp = self.get_clock().now().to_msg()
        cmd.name = list(msg.joint_names)
        cmd.position = list(desired.positions)
        # Forward velocities too if available (helps Isaac Sim's articulation driver)
        if desired.velocities:
            cmd.velocity = list(desired.velocities)

        self._pub_isaac_cmd.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = IsaacSimBridge()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
