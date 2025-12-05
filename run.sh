#!/bin/bash
#
# ROS2 Agricultural Robot - One-Click Launcher
# Works on macOS, Linux, and Windows (with Docker Desktop)
#

set -e

CONTAINER_NAME="ros2_agri"
PORT=6080

echo "🌾 ROS2 Agricultural Robot Simulation"
echo "======================================"

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker Desktop and try again."
    exit 1
fi

# Stop existing container if running
if docker ps -q -f name=$CONTAINER_NAME | grep -q .; then
    echo "⏹️  Stopping existing container..."
    docker stop $CONTAINER_NAME > /dev/null 2>&1 || true
fi

# Remove existing container
if docker ps -aq -f name=$CONTAINER_NAME | grep -q .; then
    echo "🗑️  Removing old container..."
    docker rm $CONTAINER_NAME > /dev/null 2>&1 || true
fi

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "🐳 Starting Docker container..."
docker run -d --name $CONTAINER_NAME \
    --platform linux/amd64 \
    -p $PORT:80 \
    --security-opt seccomp=unconfined \
    -v "$SCRIPT_DIR/src":/home/ubuntu/ws/src \
    tiryoh/ros2-desktop-vnc:humble

echo "⏳ Waiting for container to initialize (15 seconds)..."
sleep 15

echo "📦 Installing ROS2 dependencies..."
docker exec -it $CONTAINER_NAME bash -c "sudo apt-get update -qq && sudo apt-get install -y -qq ros-humble-joint-state-publisher ros-humble-joint-state-publisher-gui ros-humble-xacro > /dev/null 2>&1"

echo "🔨 Building ROS2 workspace..."
docker exec -it $CONTAINER_NAME bash -c "cd /home/ubuntu/ws && source /opt/ros/humble/setup.bash && colcon build --symlink-install"

echo ""
echo "✅ Setup complete!"
echo ""
echo "======================================"
echo "📺 Open your browser to: http://localhost:$PORT"
echo "======================================"
echo ""
echo "📋 In the VNC desktop, open a terminal and run:"
echo ""
echo "   cd /home/ubuntu/ws && source /opt/ros/humble/setup.bash && source install/setup.bash"
echo "   ros2 launch agricultural_robot_description display_robot.launch.py"
echo ""
echo "🎮 To configure RViz:"
echo "   1. Set 'Fixed Frame' to 'base_link'"
echo "   2. Click 'Add' → 'RobotModel'"
echo "   3. Set 'Description Topic' to '/robot_description'"
echo ""
echo "🛑 To stop: ./stop.sh"
echo ""

# Try to open browser automatically
if command -v open > /dev/null 2>&1; then
    # macOS
    open "http://localhost:$PORT"
elif command -v xdg-open > /dev/null 2>&1; then
    # Linux
    xdg-open "http://localhost:$PORT"
elif command -v start > /dev/null 2>&1; then
    # Windows
    start "http://localhost:$PORT"
fi
