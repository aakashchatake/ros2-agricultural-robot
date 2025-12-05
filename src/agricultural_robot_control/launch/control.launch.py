#!/usr/bin/env python3
"""Launch file for agricultural robot control nodes"""

from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        # Odometry Publisher
        Node(
            package='agricultural_robot_control',
            executable='odometry_publisher.py',
            name='odometry_publisher',
            output='screen',
            parameters=[{
                'wheel_base': 0.5,
                'wheel_radius': 0.1,
                'publish_rate': 50.0
            }]
        ),
        
        # Motion Controller
        Node(
            package='agricultural_robot_control',
            executable='motion_controller.py',
            name='motion_controller',
            output='screen'
        ),
    ])
