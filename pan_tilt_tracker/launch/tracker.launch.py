import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    # TODO 1: build the path to params.yaml
    share_dir = get_package_share_directory('pan_tilt_tracker')
    params_file = os.path.join(share_dir, 'config', 'params.yaml')


    return LaunchDescription([
        Node(
            package='pan_tilt_tracker',
            executable='servo_sim',
            name='servo_sim',
            parameters=[params_file],
        ),
        Node(
            package='pan_tilt_tracker',
            executable='pan_tilt_controller',
            name='pan_tilt_controller',
            parameters=[params_file],
        ),
        Node(
            package='pan_tilt_tracker',
            executable='fake_target',
            name='fake_target',
            parameters=[params_file],
        ),
    ])