#!/bin/bash
# Quick Launch Script for Robot Visualization in RViz
# Requires: ROS2 Humble, Docker VNC (ros2_vnc container running)

echo "🤖 Agricultural Robot - RViz Visualization"
echo "==========================================="
echo ""

# Check if running in Docker VNC
if [ -f "/.dockerenv" ] || grep -q docker /proc/1/cgroup 2>/dev/null; then
    echo "✓ Running inside Docker container"
    export DISPLAY=:1
else
    echo "ℹ️  Run this inside Docker VNC container:"
    echo "   docker exec -it ros2_vnc bash"
    echo "   cd /root/ros2_ws"
    echo "   ./run_visualization.sh"
    echo ""
    read -p "Continue anyway? (y/n): " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Source ROS2
if [ -f "/opt/ros/humble/setup.bash" ]; then
    source /opt/ros/humble/setup.bash
else
    echo "❌ ROS2 Humble not found"
    exit 1
fi

# Build if needed
if [ ! -d "install" ]; then
    echo "Building workspace..."
    colcon build --symlink-install
fi

source install/setup.bash

echo ""
echo "Launching RViz visualization..."
echo "You should see:"
echo "  - 3D robot model"
echo "  - Joint control sliders"
echo "  - TF transform tree"
echo ""

ros2 launch agricultural_robot_bringup display_robot.launch.py
