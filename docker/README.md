Docker Usage for Project 5 (ROS2 + Gazebo)

This document explains how to run the ROS2 + Gazebo simulation using Docker (works on macOS & Linux). It uses the `osrf/ros:humble-desktop` base image which includes ROS2 and desktop tools.

Prerequisites
- Docker Desktop installed (macOS/Windows) or Docker Engine (Linux)
- XQuartz on macOS (or VcXsrv on Windows) to forward GUI applications from container

Steps to run (macOS / Linux):

1. Start XQuartz (macOS) & allow network connections and run `xhost + 127.0.0.1`
2. Open Terminal and run the helper script

```bash
cd Project_5_ROS2_Agricultural_Robot
chmod +x docker/run_docker.sh
./docker/run_docker.sh
```

3. Inside the container (a bash prompt), you’ll find your workspace built in `/home/developer/ws`. Source the ROS environment:

```bash
source /opt/ros/humble/setup.bash
source install/setup.bash
```

4. Run the Gazebo launch for the simulation:

```bash
# Gazebo + launch spawn
ros2 launch agricultural_robot_simulation gazebo_simulation.launch.py

# Or complete system (RViz + controllers)
ros2 launch agricultural_robot_bringup complete_simulation.launch.py
```

Notes & Troubleshooting
- macOS: if Gazebo cannot open the display, ensure XQuartz is running and `xhost +` allows clients. Also check `DISPLAY` env variable.
- If the container build fails due to apt issue: run the build again or inspect the log for failing package operations.
- If `rosdep` fails inside container, re-initialize as root and re-run update.

This container approach will let you simulate the robot without installing ROS2 & Gazebo on your host machine.
