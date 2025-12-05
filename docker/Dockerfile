# Dockerfile for ROS2 Humble + Gazebo ✅
# Based on osrf/ros:humble-desktop

FROM osrf/ros:humble-desktop

ENV DEBIAN_FRONTEND=noninteractive

# Update & Install dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    python3-colcon-common-extensions \
    python3-pip \
    python3-opencv \
    git \
    ros-humble-gazebo-ros-pkgs \
    ros-humble-robot-state-publisher \
    ros-humble-joint-state-publisher-gui \
    ros-humble-xacro \
    ros-humble-rviz2 \
    x11-apps \
    pulseaudio \
    && rm -rf /var/lib/apt/lists/*

# Create a user and workspace
ARG USERNAME=developer
ARG USER_UID=1000
ARG USER_GID=$USER_UID

RUN groupadd --gid $USER_GID $USERNAME \
    && useradd --uid $USER_UID --gid $USER_GID -m $USERNAME -s /bin/bash \
    && echo "$USERNAME ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/$USERNAME \
    && chmod 0440 /etc/sudoers.d/$USERNAME

USER $USERNAME
WORKDIR /home/$USERNAME/ws

# Copy workspace content into the container
# This copies the repo into /home/developer/ws
COPY --chown=$USERNAME:$USERNAME . /home/$USERNAME/ws

# Install Python build tools (for colcon extensions)
RUN pip3 install --upgrade pip || true
RUN pip3 install -U colcon-common-extensions || true

# Note: We'll build the workspace manually inside the container to avoid build errors during image creation

# Default command is a bash shell
CMD ["/bin/bash"]