"""
Harvesting Demo Launch File
Launches the agricultural robot in Gazebo with the harvesting controller

Based on Projects 2 & 3: Shows robot navigating farm and harvesting vegetables
"""

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, ExecuteProcess, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():
    # Get package directories
    pkg_description = get_package_share_directory('agricultural_robot_description')
    pkg_simulation = get_package_share_directory('agricultural_robot_simulation')
    pkg_gazebo_ros = get_package_share_directory('gazebo_ros')
    
    # Paths
    urdf_file = os.path.join(pkg_description, 'urdf', 'agricultural_robot.urdf')
    world_file = os.path.join(pkg_simulation, 'worlds', 'agricultural_field.world')
    
    # Read URDF
    with open(urdf_file, 'r') as f:
        robot_description = f.read()
    
    # Gazebo server with farm world
    gazebo_server = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_gazebo_ros, 'launch', 'gzserver.launch.py')
        ),
        launch_arguments={
            'world': world_file,
            'verbose': 'true'
        }.items()
    )
    
    # Gazebo client (GUI)
    gazebo_client = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_gazebo_ros, 'launch', 'gzclient.launch.py')
        )
    )
    
    # Robot state publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        parameters=[{'robot_description': robot_description}],
        output='screen'
    )
    
    # Spawn robot in Gazebo at starting position
    spawn_robot = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        name='spawn_entity',
        arguments=[
            '-entity', 'agricultural_robot',
            '-topic', '/robot_description',
            '-x', '-15.0',
            '-y', '-8.0',
            '-z', '0.5',
            '-Y', '0.0'
        ],
        output='screen'
    )
    
    # Joint state publisher
    joint_state_publisher = Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',
        name='joint_state_publisher',
        parameters=[{'use_gui': False}]
    )
    
    # Harvesting controller (delayed start to allow Gazebo to load)
    harvesting_controller = TimerAction(
        period=5.0,  # Wait 5 seconds for Gazebo to fully load
        actions=[
            ExecuteProcess(
                cmd=['ros2', 'run', 'agricultural_robot_simulation', 'harvesting_controller.py'],
                output='screen'
            )
        ]
    )
    
    return LaunchDescription([
        gazebo_server,
        gazebo_client,
        robot_state_publisher,
        joint_state_publisher,
        spawn_robot,
        harvesting_controller
    ])
