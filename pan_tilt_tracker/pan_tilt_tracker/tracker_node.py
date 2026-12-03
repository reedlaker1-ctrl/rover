import cv2
import numpy as np
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Point
from std_msgs.msg import Bool


class TrackerNode(Node):
    def __init__(self):
        super().__init__('tracker_node')

        self.declare_parameter('min_area', 200)
        self.declare_parameter('fps', 30.0)
        self.declare_parameter('video_path', '')
        self.declare_parameter('hsv_lower', [5, 150, 150])
        self.declare_parameter('hsv_upper', [20, 255, 255])

        self.target_pub = self.create_publisher(Point, '/target', 10)
        self.found_pub = self.create_publisher(Bool, '/target_found', 10)

        fps = self.get_parameter('fps').value
        path = self.get_parameter('video_path').value

        self.cap = cv2.VideoCapture(path)
        if not self.cap.isOpened():
            self.get_logger().error(f"Failed to open video file: {path}")

        self.timer = self.create_timer(1.0 / fps, self.timer_callback)
        

    def timer_callback(self):
        ok, frame = self.cap.read()
        if not ok:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            return
        h, w = frame.shape[:2]

        lower = np.array(self.get_parameter('hsv_lower').value)
        upper = np.array(self.get_parameter('hsv_upper').value)
        min_area = self.get_parameter('min_area').value

        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        mask = cv2.inRange(hsv, lower, upper)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        found = False
        x = 0.0
        y = 0.0

        biggest = max(contours, key=cv2.contourArea) if contours else None
        if biggest is not None and cv2.contourArea(biggest) >= min_area:
            found = True
            m = cv2.moments(biggest)
            cx = int(m['m10'] / m['m00'])
            cy = int(m['m01'] / m['m00'])
            x = (cx - w / 2) / (w / 2)
            y = (h / 2 - cy) / (h / 2)

        found_msg = Bool()
        found_msg.data = found
        self.found_pub.publish(found_msg)

        if found:
            target_msg = Point()
            target_msg.x = x
            target_msg.y = y
            target_msg.z = 0.0
            self.target_pub.publish(target_msg)


def main(args=None):
    rclpy.init(args=args)
    node = TrackerNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()