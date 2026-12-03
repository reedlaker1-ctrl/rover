import os

import cv2
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from geometry_msgs.msg import Point, Vector3
from std_msgs.msg import Bool

from pan_tilt_tracker.vision import annotate, crop_view, detect_blob


class VirtualCameraNode(Node):
    """Virtual camera + tracker.

    A big 'world' video plays. The camera sees only a window of it; the window is
    positioned by the simulated servo (/servo_state). The blob found in that window is
    published as /target, which closes the loop through the controller and servo_sim.
    """

    def __init__(self):
        super().__init__('virtual_camera')

        self.declare_parameter('video_path', '')       # the big world video
        self.declare_parameter('hsv_lower', [5, 150, 150])
        self.declare_parameter('hsv_upper', [20, 255, 255])
        self.declare_parameter('min_area', 200)
        self.declare_parameter('fps', 30.0)
        self.declare_parameter('view_width', 640)
        self.declare_parameter('view_height', 480)
        self.declare_parameter('half_fov', 0.5)        # rad, view center to horizontal edge
        self.declare_parameter('record_path', '')      # '' = do not record
        self.declare_parameter('show', True)           # live window

        self.target_pub = self.create_publisher(Point, '/target', 10)
        self.found_pub = self.create_publisher(Bool, '/target_found', 10)
        self.create_subscription(Vector3, '/servo_state', self.servo_state_callback, 10)

        self.pan = 0.0
        self.tilt = 0.0
        self.writer = None

        path = self.get_parameter('video_path').value
        self.cap = cv2.VideoCapture(path)
        if not self.cap.isOpened():
            self.get_logger().error(f'Failed to open video file: {path}')

        fps = self.get_parameter('fps').value
        self.timer = self.create_timer(1.0 / fps, self.timer_callback)

    def servo_state_callback(self, msg):
        self.pan = msg.x
        self.tilt = msg.y

    def timer_callback(self):
        ok, world = self.cap.read()
        if not ok:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            return

        view_w = self.get_parameter('view_width').value
        view_h = self.get_parameter('view_height').value
        half_fov = self.get_parameter('half_fov').value
        px_per_rad = view_w / (2.0 * half_fov)

        view = crop_view(world, self.pan, self.tilt, view_w, view_h, px_per_rad)
        found, x, y, cx, cy = detect_blob(
            view,
            self.get_parameter('hsv_lower').value,
            self.get_parameter('hsv_upper').value,
            self.get_parameter('min_area').value,
        )

        found_msg = Bool()
        found_msg.data = found
        self.found_pub.publish(found_msg)
        if found:
            target_msg = Point()
            target_msg.x = x
            target_msg.y = y
            target_msg.z = 0.0
            self.target_pub.publish(target_msg)

        annotate(view, found, x, y, cx, cy, self.pan, self.tilt)
        self.record(view)
        if self.get_parameter('show').value:
            cv2.imshow('tracker view', view)
            cv2.waitKey(1)

    def record(self, view):
        record_path = self.get_parameter('record_path').value
        if not record_path:
            return
        if self.writer is None:
            record_path = os.path.expanduser(record_path)
            h, w = view.shape[:2]
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            self.writer = cv2.VideoWriter(record_path, fourcc,
                                          self.get_parameter('fps').value, (w, h))
            self.get_logger().info(f'Recording camera view to {record_path}')
        self.writer.write(view)

    def close(self):
        if self.writer is not None:
            self.writer.release()
            self.writer = None
        self.cap.release()
        if self.get_parameter('show').value:
            cv2.destroyAllWindows()


def main(args=None):
    rclpy.init(args=args)
    node = VirtualCameraNode()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.close()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
