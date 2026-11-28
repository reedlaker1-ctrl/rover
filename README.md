# Camera tracker (ROS 2)

A ROS2 package designed to allow a dual-servo-mounted camera to track an object of interest.


## Architecture
![Node graph](docs/rosgraph.png)

## Topics

| Topic | Type | Units / meaning | Publisher | Subscriber |
|-------|------|-----------------|-----------|------------|
| /target | geometry_msgs/Point | Normalized offset of target from image center, x and y each in [-1, 1] (x positive = right, y positive = up) | fake_target/ tracker_node | pan_tilt_controller |
| /target_found | std_msgs/Bool | True if target is currently visible | fake_target | pan_tilt_controller |
| /servo_cmd | geometry_msgs/Vector3 | x = pan angle, y = tilt angle | pan_tilt_controller | servo_sim |
| /servo_state | geometry_msgs/Vector3 | x = pan angle, y = tilt angle | servo_sim | fake_target


## Setup

Requires Ubuntu 22.04 and ROS 2 Humble.

## Design Decisions
### Lost targets are signaled on a separate /target_found topic
The target source publishes on separate target_found boolean alongside target. When false, target can be ignored. Controller holds last command until target is back in range. 

### Servo commands are published in absolute angles in /servo_cmd topic
This allows both virtual and physical servo to operate using same framework. Hardware limits will be configured by the device.




