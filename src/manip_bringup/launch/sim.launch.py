"""Simulated FR3 in Gazebo Harmonic, built on the upstream Franka bringup."""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def _include_simulation(context):
    headless = LaunchConfiguration('headless').perform(context).lower() == 'true'
    # -r: start unpaused, -s: server only (no GUI).
    gz_args = '-r -s empty.sdf' if headless else '-r empty.sdf'
    rviz = 'false' if headless else LaunchConfiguration('rviz').perform(context)

    upstream = PathJoinSubstitution([
        FindPackageShare('franka_gazebo_bringup'),
        'launch',
        'gazebo_franka_arm_example_controller.launch.py',
    ])
    arguments = {
        'robot_type': 'fr3',
        'load_gripper': 'false',
        'controller': 'gravity_compensation_example_controller',
        'gz_args': gz_args,
        'rviz': rviz,
    }
    return [IncludeLaunchDescription(
        PythonLaunchDescriptionSource(upstream),
        launch_arguments=arguments.items(),
    )]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('headless', default_value='false',
                              description='Run the Gazebo server without any GUI.'),
        DeclareLaunchArgument('rviz', default_value='true',
                              description='Start RViz (ignored when headless).'),
        OpaqueFunction(function=_include_simulation),
    ])