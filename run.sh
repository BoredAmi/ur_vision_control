#!/bin/bash
# Usage: ./run.sh [launch arguments], e.g. ./run.sh mode:=aruco
set -e
cd "$(dirname "$0")"

docker build -t ur_vision_control .

devices=()
args=()
if [ -e /dev/video0 ]; then
    for dev in /dev/video*; do
        devices+=(--device "$dev")
    done
else
    echo "No camera found, starting without it"
    args+=(camera:=false)
fi
if [ -d /dev/dri ]; then
    devices+=(--device /dev/dri)
fi

xhost +local:root > /dev/null
trap 'xhost -local:root > /dev/null' EXIT

# ROS_LOCALHOST_ONLY keeps other groups in the lab from moving our robot
docker run --rm -it --name ur_vision_control \
    --net=host \
    -e DISPLAY \
    -e QT_X11_NO_MITSHM=1 \
    -e ROS_LOCALHOST_ONLY=1 \
    -v /tmp/.X11-unix:/tmp/.X11-unix \
    "${devices[@]}" \
    ur_vision_control \
    ros2 launch ur_vision_control control.launch.py "${args[@]}" "$@"
