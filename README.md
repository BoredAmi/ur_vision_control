# ur_vision_control

Control a UR5 arm using a camera image in ROS 2 Humble.

- **Click mode**: shows the camera image with a horizontal middle line. Clicking above moves the arm up, clicking below moves it down.
- **ArUco mode**: detects a `DICT_4X4_50` marker. Marker centre above the middle line moves the arm up, below moves it down. No marker publishes nothing so the arm stops after its current move.

## Nodes and topics

```
usb_cam --/image_raw--> click_node or aruco_node --/direction--> ur_controller --> UR5
        (external)          (sensor_msgs/Image)   (std_msgs/Int8)
                                                  1 = up, -1 = down
```

Only one vision node runs at a time, selected via the `mode` launch argument.

## Authors

- **wojtess** — vision (`click_node`, `aruco_node`, `config/usb_cam.yaml`, `README.md`)
- **BoredAmi** — robot control (`ur_controller`, `launch/control.launch.py`, `Dockerfile`, `run.sh`)

## Install (without Docker)

Requires Ubuntu 22.04 and ROS 2 Humble.

```bash
mkdir -p ~/ws/src
cd ~/ws/src
git clone <repo-url> ur_vision_control
cd ~/ws
rosdep update
rosdep install --from-paths src --ignore-src -y
colcon build
source install/setup.bash
```

If `cv_bridge` fails with `_ARRAY_API not found` or `cv2.imshow` reports it is not implemented (pip NumPy 2 / headless OpenCV shadowing apt packages), install `python3-opencv` with apt and run with:

```bash
export PYTHONNOUSERSITE=1
```

## Run with Docker

`run.sh` builds the `ur_vision_control` image, forwards X11 and `/dev/video*` / `/dev/dri` if present (automatically adding `camera:=false` when `/dev/video0` is missing), and launches `control.launch.py` with `ROS_LOCALHOST_ONLY=1`:

```bash
./run.sh mode:=click
./run.sh mode:=aruco
./run.sh mode:=aruco camera:=false
```

Any extra launch arguments passed to `./run.sh` are forwarded to `ros2 launch`.

## Run without Docker

```bash
ros2 launch ur_vision_control control.launch.py mode:=click
ros2 launch ur_vision_control control.launch.py mode:=aruco
ros2 launch ur_vision_control control.launch.py mode:=aruco camera:=false
```

## Launch arguments

| Argument | Default | Choices | Description |
|---|---|---|---|
| `mode` | `click` | `click`, `aruco` | Vision node to run |
| `camera` | `true` | `true`, `false` | Start `usb_cam` |
| `fake` | `true` | `true`, `false` | Use fake hardware instead of a real UR5 |
| `robot_ip` | `127.0.0.1` | IP address | Robot address when `fake:=false` |
| `rviz` | `true` | `true`, `false` | Launch RViz |

## ArUco marker

Print or display a `DICT_4X4_50` marker with ID `0`. You can generate one with OpenCV 4.5.4 (Ubuntu 22.04 apt):

```bash
python3 -c "import cv2; d = cv2.aruco.Dictionary_get(cv2.aruco.DICT_4X4_50); cv2.imwrite('marker_0.png', cv2.aruco.drawMarker(d, 0, 400))"
```

## Camera config

`config/usb_cam.yaml` sets:
- `video_device`: `/dev/video0`
- `image_width`: `640`
- `image_height`: `360`
- `framerate`: `30.0`
- `pixel_format`: `yuyv2rgb`

## Playing the test recording

`bags/aruco_demo` is a synthetic 10 s recording (`320x180`, 10 fps, zstd compressed, 65.5 KiB) with a `DICT_4X4_50` marker (ID `0`) moving smoothly from the top half to the bottom half, then disappearing. Play it back without a camera:

```bash
ros2 launch ur_vision_control control.launch.py mode:=aruco camera:=false
ros2 bag play bags/aruco_demo --loop
```
