#!/bin/bash
cd ~/ws
source /opt/ros/humble/setup.bash
source install/setup.bash

# Launch robot state publisher and joint state publisher in background
ros2 run robot_state_publisher robot_state_publisher --ros-args -p robot_description:="$(xacro ~/ws/src/agricultural_robot_description/agricultural_robot.urdf.xacro)" &
ros2 run joint_state_publisher_gui joint_state_publisher_gui &

sleep 2

# Launch RViz with default config
rviz2
