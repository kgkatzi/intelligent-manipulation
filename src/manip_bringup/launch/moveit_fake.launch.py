"""MoveIt 2 for the FR3 on fake (mock) hardware: planning without physics."""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    upstream = PathJoinSubstitution([
        FindPackageShare('franka_fr3_moveit_config'), 'launch', 'moveit.launch.py'])

    return LaunchDescription([
        DeclareLaunchArgument('use_rviz', default_value='true',
                              description='Start RViz with the MoveIt plugin.'),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(upstream),
            launch_arguments={
                # Required by the upstream file, unused with fake hardware.
                'robot_ip': 'dont-care',
                'use_fake_hardware': 'true',
                'load_gripper': 'true',
                'use_rviz': LaunchConfiguration('use_rviz'),
            }.items(),
        ),
    ])