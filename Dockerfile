FROM ros:humble-ros-base

WORKDIR /ws

# copied first so code changes don't reinstall the dependencies
COPY package.xml src/ur_vision_control/
RUN apt-get update && \
    rosdep update && \
    rosdep install --from-paths src --ignore-src -y && \
    rm -rf /var/lib/apt/lists/*

COPY . src/ur_vision_control
RUN . /opt/ros/humble/setup.sh && colcon build

RUN sed -i 's|/opt/ros/$ROS_DISTRO/setup.bash|/ws/install/setup.bash|' /ros_entrypoint.sh
