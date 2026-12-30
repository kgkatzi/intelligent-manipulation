"""Integration smoke test: the headless FR3 simulation starts and holds its pose."""

import time
import unittest

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare
import launch_testing.actions
import pytest
import rclpy
from rclpy.qos import qos_profile_sensor_data
from rosgraph_msgs.msg import Clock
from sensor_msgs.msg import JointState

ARM_JOINTS = [f'fr3_joint{i}' for i in range(1, 8)]
STARTUP_TIMEOUT_S = 120.0
SETTLE_SIM_S = 2.0
HOLD_SIM_S = 3.0
MAX_DRIFT_RAD = 0.05


@pytest.mark.launch_test
def generate_test_description():
    sim = PathJoinSubstitution(
        [FindPackageShare('manip_bringup'), 'launch', 'sim.launch.py'])
    return LaunchDescription([
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(sim),
            launch_arguments={'headless': 'true'}.items()),
        launch_testing.actions.ReadyToTest(),
    ])


class TestSimulationSmoke(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        rclpy.init()

    @classmethod
    def tearDownClass(cls):
        rclpy.shutdown()

    def setUp(self):
        self.node = rclpy.create_node('sim_smoke_test')
        self.positions = None
        self.sim_time = None
        self.node.create_subscription(JointState, '/joint_states', self._on_joints, 10)
        self.node.create_subscription(
            Clock, '/clock', self._on_clock, qos_profile_sensor_data)

    def tearDown(self):
        self.node.destroy_node()

    def _on_joints(self, msg):
        by_name = dict(zip(msg.name, msg.position))
        if all(name in by_name for name in ARM_JOINTS):
            self.positions = [by_name[name] for name in ARM_JOINTS]

    def _on_clock(self, msg):
        self.sim_time = msg.clock.sec + msg.clock.nanosec * 1e-9

    def _spin_until(self, condition, timeout_s):
        deadline = time.monotonic() + timeout_s
        while time.monotonic() < deadline:
            rclpy.spin_once(self.node, timeout_sec=0.1)
            if condition():
                return True
        return False

    def _wait_for_data(self):
        ready = self._spin_until(
            lambda: self.positions is not None and self.sim_time is not None,
            STARTUP_TIMEOUT_S)
        self.assertTrue(ready, 'No joint states or clock received')

    def _wait_sim_seconds(self, duration):
        target = self.sim_time + duration
        self.assertTrue(
            self._spin_until(lambda: self.sim_time >= target, 60.0),
            'Simulation clock is not advancing')

    def test_arm_holds_position_under_gravity(self):
        self._wait_for_data()
        self._wait_sim_seconds(SETTLE_SIM_S)
        start = list(self.positions)
        self._wait_sim_seconds(HOLD_SIM_S)
        drift = max(abs(a - b) for a, b in zip(start, self.positions))
        print(f'Max joint drift over {HOLD_SIM_S} s: {drift:.6f} rad')
        self.assertLess(drift, MAX_DRIFT_RAD)