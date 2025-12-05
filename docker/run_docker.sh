#!/usr/bin/env bash

# Simple helper script to run ROS2 + Gazebo container
# Usage: ./run_docker.sh

set -e

IMAGE_NAME=agri_ros:humble
CONTAINER_NAME=agri_ros_sim

# Build the image (if needed) - use x86_64 platform for Apple Silicon compatibility
docker build --platform linux/amd64 -t $IMAGE_NAME -f docker/Dockerfile .

# macOS: using XQuartz for GUI. Ensure XQuartz is running and allow network clients.
# Run `xhost + 127.0.0.1` (or `xhost +` temporarily) on host to permit container display access.

# Start the container and open a bash shell
# Use `--ipc=host` and `--privileged` to allow simulator devices when needed (if using host hardware)

docker run --rm -it \
    --platform linux/amd64 \
    --env="DISPLAY=${DISPLAY:-host.docker.internal:0}" \
    --env="QT_X11_NO_MITSHM=1" \
    --volume="/tmp/.X11-unix:/tmp/.X11-unix:rw" \
    --volume="${PWD}:/home/developer/ws:rw" \
    --workdir="/home/developer/ws" \
    --name $CONTAINER_NAME \
    $IMAGE_NAME /bin/bash -lc "source /opt/ros/humble/setup.bash && source install/setup.bash && bash"

# After container starts, run:
# ros2 launch agricultural_robot_simulation gazebo_simulation.launch.py
# or: ros2 launch agricultural_robot_bringup complete_simulation.launch.py
