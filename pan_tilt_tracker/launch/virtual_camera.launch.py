import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    share_dir = get_package_share_directory('pan_tilt_tracker')
    params_file = os.path.join(share_dir, 'config', 'params.yaml')            # servo_sim + controller
    camera_params = os.path.join(share_dir, 'config', 'virtual_camera.yaml')  # virtual camera
    world_video = os.path.join(share_dir, 'data', 'world.mp4')
    record_path = os.path.expanduser('~/tracker_demo.mp4')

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
            executable='virtual_camera',
            name='virtual_camera',
            parameters=[camera_params, {'video_path': world_video,
                                        'record_path': record_path}],
        ),
    ])
