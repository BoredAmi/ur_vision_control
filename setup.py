from glob import glob

from setuptools import setup

package_name = 'ur_vision_control'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
        ('share/' + package_name + '/config', glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='BoredAmi',
    maintainer_email='user@example.com',
    description='Control a UR5 arm with mouse clicks or an ArUco marker',
    license='MIT',
    entry_points={
        'console_scripts': [
            'click_node = ur_vision_control.click_node:main',
            'aruco_node = ur_vision_control.aruco_node:main',
            'ur_controller = ur_vision_control.ur_controller:main',
        ],
    },
)
