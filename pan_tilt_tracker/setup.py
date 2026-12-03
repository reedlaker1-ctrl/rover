from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'pan_tilt_tracker'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
        (os.path.join('share', package_name, 'data'), glob('data/*.mp4')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='reedlaker',
    maintainer_email='reed.laker1@gmail.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'fake_target = pan_tilt_tracker.fake_target:main',
            'pan_tilt_controller = pan_tilt_tracker.pan_tilt_controller:main',
            'servo_sim = pan_tilt_tracker.servo_sim:main',
            'tracker_node = pan_tilt_tracker.tracker_node:main',
            'virtual_camera = pan_tilt_tracker.virtual_camera_node:main',
        ],
    },
)
