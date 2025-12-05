#!/usr/bin/env python3

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch.launch_description_sources import PythonLaunchDescriptionSource

def generate_launch_description():
    # Package directories
    pkg_bringup = FindPackageShare('agricultural_robot_bringup').find('agricultural_robot_bringup')
    pkg_simulation = FindPackageShare('agricultural_robot_simulation').find('agricultural_robot_simulation')
    pkg_description = FindPackageShare('agricultural_robot_description').find('agricultural_robot_description')
    
    # Launch configuration variables
    use_sim_time = LaunchConfiguration('use_sim_time')
    
    # Declare launch arguments
    declare_use_sim_time_cmd = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true',
        description='Use simulation (Gazebo) clock if true'
    )
    
    # Include Gazebo simulation
    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([pkg_simulation, 'launch', 'gazebo_simulation.launch.py'])
        ]),
        launch_arguments={'use_sim_time': use_sim_time}.items()
    )
    
    # Include robot description for RViz
    robot_display_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([pkg_description, 'launch', 'display_robot.launch.py'])
        ]),
        launch_arguments={'use_sim_time': use_sim_time}.items()
    )
    
    # Motion controller
    motion_controller_node = Node(
        package='agricultural_robot_control',
        executable='motion_controller.py',
        name='motion_controller',
        output='screen',
        parameters=[{'use_sim_time': use_sim_time}]
    )
    
    # Harvesting controller
    harvesting_controller_node = Node(
        package='agricultural_robot_control',
        executable='harvesting_controller.py',
        name='harvesting_controller',
        output='screen',
        parameters=[{'use_sim_time': use_sim_time}]
    )
    
    return LaunchDescription([
        declare_use_sim_time_cmd,
        gazebo_launch,
        robot_display_launch,
        motion_controller_node,
        harvesting_controller_node
    ])