"""Integration smoke test: MoveIt plans a joint-space motion for the FR3."""

import math
import time
import unittest

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare
import launch_testing.actions
from moveit_msgs.action import MoveGroup
from moveit_msgs.msg import Constraints, JointConstraint, MoveItErrorCodes
import pytest
import rclpy
from rclpy.action import ActionClient
from sensor_msgs.msg import JointState

GOAL = [0.5, -math.pi / 4, 0.0, -3 * math.pi / 4, 0.0, math.pi / 2, math.pi / 4]
JOINTS = [f'fr3_joint{i}' for i in range(1, 8)]
TIMEOUT_S = 120.0


@pytest.mark.launch_test
def generate_test_description():
    moveit = PathJoinSubstitution(
        [FindPackageShare('manip_bringup'), 'launch', 'moveit_fake.launch.py'])
    return LaunchDescription([
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(moveit),
            launch_arguments={'use_rviz': 'false'}.items()),
        launch_testing.actions.ReadyToTest(),
    ])


class TestMoveItPlanning(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        rclpy.init()

    @classmethod
    def tearDownClass(cls):
        rclpy.shutdown()

    def setUp(self):
        self.node = rclpy.create_node('moveit_smoke_test')
        self.client = ActionClient(self.node, MoveGroup, '/move_action')

    def tearDown(self):
        self.client.destroy()
        self.node.destroy_node()

    def _wait_for_arm_state(self):
        received = []

        def on_state(msg):
            by_name = dict(zip(msg.name, msg.position))
            # Joint 4 is strictly negative on the FR3: zero means not ready yet.
            if by_name.get('fr3_joint4', 0.0) < -0.1:
                received.append(True)

        self.node.create_subscription(JointState, '/joint_states', on_state, 10)
        deadline = time.monotonic() + TIMEOUT_S
        while not received and time.monotonic() < deadline:
            rclpy.spin_once(self.node, timeout_sec=0.1)
        self.assertTrue(received, 'No valid arm state on /joint_states')

    def _make_goal(self):
        constraints = Constraints()
        for name, position in zip(JOINTS, GOAL):
            constraints.joint_constraints.append(JointConstraint(
                joint_name=name, position=position,
                tolerance_above=0.001, tolerance_below=0.001, weight=1.0))

        goal = MoveGroup.Goal()
        goal.request.group_name = 'fr3_arm'
        goal.request.num_planning_attempts = 5
        goal.request.allowed_planning_time = 5.0
        goal.request.start_state.is_diff = True
        goal.request.goal_constraints = [constraints]
        goal.planning_options.plan_only = True
        goal.planning_options.planning_scene_diff.is_diff = True
        goal.planning_options.planning_scene_diff.robot_state.is_diff = True
        return goal

    def _plan_once(self):
        send_future = self.client.send_goal_async(self._make_goal())
        rclpy.spin_until_future_complete(self.node, send_future, timeout_sec=30.0)
        handle = send_future.result()
        if handle is None or not handle.accepted:
            return None
        result_future = handle.get_result_async()
        rclpy.spin_until_future_complete(self.node, result_future, timeout_sec=30.0)
        response = result_future.result()
        return None if response is None else response.result

    def test_plans_joint_goal(self):
        self.assertTrue(self.client.wait_for_server(timeout_sec=TIMEOUT_S))
        self._wait_for_arm_state()

        # move_group may still be initialising its state monitor, so retry.
        result = None
        for _ in range(5):
            result = self._plan_once()
            if result and result.error_code.val == MoveItErrorCodes.SUCCESS:
                break
            time.sleep(2.0)

        self.assertIsNotNone(result, 'move_group returned no result')
        self.assertEqual(result.error_code.val, MoveItErrorCodes.SUCCESS)
        points = result.planned_trajectory.joint_trajectory.points
        self.assertGreater(len(points), 1)
        names = result.planned_trajectory.joint_trajectory.joint_names
        final = dict(zip(names, points[-1].positions))
        for name, position in zip(JOINTS, GOAL):
            self.assertAlmostEqual(final[name], position, delta=0.01)
        print(f'Planning time: {result.planning_time:.3f} s, points: {len(points)}')