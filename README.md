# 🌾 ROS2 Agricultural Robot Simulation

A complete ROS2 Humble robot simulation for agricultural applications, featuring a 4-wheeled robot with sensors (LIDAR, Camera, IMU) and a harvesting arm.

![ROS2](https://img.shields.io/badge/ROS2-Humble-blue)
![Gazebo](https://img.shields.io/badge/Gazebo-Classic-orange)
![Docker](https://img.shields.io/badge/Docker-Supported-green)
![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey)

## 🤖 Robot Features

- **Base**: 2m × 1.2m × 0.8m agricultural platform (850kg)
- **Drive**: 4-wheel differential drive system
- **Sensors**:
  - 360° LIDAR scanner (10m range)
  - RGB-D Camera (640×480)
  - IMU sensor (100Hz)
- **Actuator**: Revolute harvesting arm with end effector

## 🚀 Quick Start - Two Options!

### Option 1: Harvesting Demo (Easiest - No ROS2 Required!)

**Watch the robot autonomously harvest vegetables!**

```bash
# Clone the repository
git clone https://github.com/aakashchatake/ros2-agricultural-robot.git
cd ros2-agricultural-robot

# Run the demo (just needs Python + pygame)
./run_demo.sh
```

This shows a 2D visualization of the robot:
- 🌾 Navigating through 4 crop rows
- 🍅 Harvesting ripe tomatoes and aubergines
- 📊 Live statistics tracking
- 🔄 Auto-restart for continuous demo

**Controls:** SPACE/R to restart, ESC to exit

### Option 2: Full ROS2 Visualization (Advanced)

**See the 3D robot model in RViz**

Requires Docker VNC container running:

```bash
# Start VNC container
docker run -d --name ros2_vnc --platform linux/amd64 -p 6080:80 \
  tiryoh/ros2-desktop-vnc:humble

# Access via browser: http://localhost:6080
# Inside VNC terminal:
cd /home/ubuntu
git clone https://github.com/aakashchatake/ros2-agricultural-robot.git
cd ros2-agricultural-robot

# Copy files and build
cp -r src /root/ros2_ws/
cd /root/ros2_ws
colcon build --symlink-install
source install/setup.bash

# Launch RViz visualization
ros2 launch agricultural_robot_bringup display_robot.launch.py
```

Or use the quick script: `./run_visualization.sh`

### Manual Docker Commands

```bash
# Start the VNC container
docker run -d --name ros2_agri \
  --platform linux/amd64 \
  -p 6080:80 \
  --security-opt seccomp=unconfined \
  -v "$(pwd)/src":/home/ubuntu/ws/src \
  tiryoh/ros2-desktop-vnc:humble

# Wait for container to start (10 seconds)
sleep 10

# Install dependencies
docker exec -it ros2_agri bash -c "sudo apt-get update && sudo apt-get install -y ros-humble-joint-state-publisher ros-humble-joint-state-publisher-gui ros-humble-xacro"

# Build the workspace
docker exec -it ros2_agri bash -c "cd /home/ubuntu/ws && source /opt/ros/humble/setup.bash && colcon build --symlink-install"

# Open http://localhost:6080 in your browser
# Then run in VNC terminal:
# cd /home/ubuntu/ws && source /opt/ros/humble/setup.bash && source install/setup.bash && ros2 launch agricultural_robot_description display_robot.launch.py
```

## 📁 Project Structure

```
Project_5_ROS2_Agricultural_Robot/
├── README.md                              # This file
├── run.sh                                 # One-click launcher script
├── stop.sh                                # Stop and cleanup script
├── docker/
│   ├── Dockerfile                         # Custom Docker image (optional)
│   └── README.md                          # Docker documentation
└── src/
    ├── agricultural_robot_description/    # Robot URDF model
    │   ├── agricultural_robot.urdf.xacro  # Main robot description
    │   ├── launch/
    │   │   └── display_robot.launch.py    # RViz visualization launch
    │   └── rviz/
    │       └── agricultural_robot.rviz    # RViz configuration
    ├── agricultural_robot_control/        # Control nodes
    │   ├── motion_controller.py
    │   ├── harvesting_controller.py
    │   └── odometry_publisher.py
    ├── agricultural_robot_simulation/     # Gazebo simulation
    │   ├── launch/
    │   │   └── gazebo_simulation.launch.py
    │   └── worlds/
    │       └── agricultural_field.world
    └── agricultural_robot_bringup/        # Complete system launch
        └── launch/
            └── complete_simulation.launch.py
```

## 🖥️ Viewing the Robot

After starting the container and opening http://localhost:6080:

### In RViz (Visualization Only)
1. Open a terminal in VNC (right-click desktop → Terminal)
2. Run:
   ```bash
   cd /home/ubuntu/ws && source /opt/ros/humble/setup.bash && source install/setup.bash
   ros2 launch agricultural_robot_description display_robot.launch.py
   ```
3. In RViz:
   - Set **Fixed Frame** to `base_link`
   - Click **Add** → **RobotModel**
   - Set **Description Topic** to `/robot_description`

### In Gazebo (Physics Simulation)
1. Open a terminal in VNC
2. Run:
   ```bash
   cd /home/ubuntu/ws && source /opt/ros/humble/setup.bash && source install/setup.bash
   ros2 launch agricultural_robot_simulation gazebo_simulation.launch.py
   ```

### Move the Robot (in Gazebo)
```bash
# In another terminal
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.5}, angular: {z: 0.3}}" -r 10
```

### Harvesting Demo Without Gazebo (Pygame)

Need a quick demo for stakeholders without spinning up Gazebo? Use the lightweight 2D visualization:

```bash
# Run directly on host (requires Python 3 + pygame) or inside the VNC terminal
python3 harvesting_visualization.py                # single run
python3 harvesting_visualization.py --auto-loop    # restart automatically after each harvest
```

Controls:

- `SPACE` or `R` – restart the demo instantly so you can showcase repeated harvest cycles
- `ESC` – quit the viewer

At the end of each run the robot docks at the warehouse bins and a banner reminds you to relaunch, so repeated demos stay smooth.

## 🔧 Native Installation (Ubuntu 22.04)

If you're on Ubuntu 22.04 with ROS2 Humble installed:

```bash
# Install dependencies
sudo apt-get install -y \
  ros-humble-gazebo-ros-pkgs \
  ros-humble-joint-state-publisher \
  ros-humble-joint-state-publisher-gui \
  ros-humble-xacro \
  ros-humble-robot-state-publisher

# Clone and build
git clone https://github.com/YOUR_USERNAME/ros2-agricultural-robot.git
cd ros2-agricultural-robot
source /opt/ros/humble/setup.bash
colcon build --symlink-install
source install/setup.bash

# Launch
ros2 launch agricultural_robot_description display_robot.launch.py
```

## 🎮 ROS2 Topics

| Topic | Type | Description |
|-------|------|-------------|
| `/cmd_vel` | `geometry_msgs/Twist` | Velocity commands |
| `/odom` | `nav_msgs/Odometry` | Robot odometry |
| `/scan` | `sensor_msgs/LaserScan` | LIDAR data |
| `/imu/data` | `sensor_msgs/Imu` | IMU readings |
| `/camera/image_raw` | `sensor_msgs/Image` | Camera feed |
| `/joint_states` | `sensor_msgs/JointState` | Joint positions |
| `/robot_description` | `std_msgs/String` | URDF model |

## 🛠️ Troubleshooting

### Container won't start

```bash
docker stop ros2_agri && docker rm ros2_agri
./run.sh
```

### VNC shows blank screen

- Wait 30 seconds for the desktop to load
- Try refreshing the browser

### Robot not visible in RViz

1. Check Fixed Frame is set to `base_link`
2. Add RobotModel display
3. Set Description Topic to `/robot_description`

### Gazebo crashes

- Gazebo is resource-intensive with Docker emulation
- Try RViz first (lighter weight)
- Increase Docker memory allocation

## 👥 Team

BITS Pilani - AI/ML for Robotics (S3)

## 📄 License

MIT License - Feel free to use and modify for educational purposes.
