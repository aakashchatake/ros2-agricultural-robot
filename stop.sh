#!/bin/bash
#
# ROS2 Agricultural Robot - Stop Script
#

CONTAINER_NAME="ros2_agri"

echo "🛑 Stopping ROS2 Agricultural Robot..."

if docker ps -q -f name=$CONTAINER_NAME | grep -q .; then
    docker stop $CONTAINER_NAME
    echo "✅ Container stopped"
else
    echo "ℹ️  Container was not running"
fi

if docker ps -aq -f name=$CONTAINER_NAME | grep -q .; then
    docker rm $CONTAINER_NAME
    echo "✅ Container removed"
fi

echo "🧹 Cleanup complete!"
