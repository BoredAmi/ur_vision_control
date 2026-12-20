from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    args = [
        DeclareLaunchArgument('mode', default_value='click', choices=['click', 'aruco']),
        DeclareLaunchArgument('camera', default_value='true', choices=['true', 'false'],
                              description='Start usb_cam'),
        DeclareLaunchArgument('fake', default_value='true', choices=['true', 'false'],
                              description='Simulate the robot instead of connecting to it'),
        DeclareLaunchArgument('robot_ip', default_value='127.0.0.1',
                              description='Robot address, used when fake is false'),
        DeclareLaunchArgument('rviz', default_value='true', choices=['true', 'false']),
    ]

    camera = Node(
        package='usb_cam',
        executable='usb_cam_node_exe',
        parameters=[PathJoinSubstitution(
            [FindPackageShare('ur_vision_control'), 'config', 'usb_cam.yaml'])],
        output='screen',
        condition=IfCondition(LaunchConfiguration('camera')),
    )

    vision = Node(
        package='ur_vision_control',
        executable=[LaunchConfiguration('mode'), '_node'],
        output='screen',
    )

    controller = Node(
        package='ur_vision_control',
        executable='ur_controller',
        output='screen',
    )

    robot = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(PathJoinSubstitution(
            [FindPackageShare('ur_robot_driver'), 'launch', 'ur_control.launch.py'])),
        launch_arguments={
            'ur_type': 'ur5',
            'robot_ip': LaunchConfiguration('robot_ip'),
            'use_fake_hardware': LaunchConfiguration('fake'),
            'launch_rviz': LaunchConfiguration('rviz'),
        }.items(),
    )

    return LaunchDescription(args + [camera, vision, controller, robot])
