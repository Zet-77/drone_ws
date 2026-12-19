import cv2
import rclpy
from cv_bridge import CvBridge
from rclpy.node import Node
from sensor_msgs.msg import Image


class VideoSource(Node):
    def __init__(self):
        super().__init__('video_source')
        self.source = str(self.declare_parameter(
            'source', ''
        ).value)
        self.fps = float(self.declare_parameter('fps', 30.0).value)
        self.loop = bool(self.declare_parameter('loop', True).value)

        if not self.source:
            raise RuntimeError(
                'Video source is required: set source to a file, RTSP URL, '
                'or V4L2 camera index'
            )

        capture_source = (
            int(self.source) if self.source.isdigit() else self.source
        )
        self.capture = cv2.VideoCapture(capture_source)
        if not self.capture.isOpened():
            raise RuntimeError(f'Could not open video source: {self.source}')

        self.bridge = CvBridge()
        self.publisher = self.create_publisher(Image, 'camera/image_raw', 10)
        self.timer = self.create_timer(1.0 / max(self.fps, 1.0), self.publish)

    def publish(self):
        ok, frame = self.capture.read()
        if not ok:
            if self.loop:
                self.capture.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ok, frame = self.capture.read()
        if not ok:
            self.get_logger().warn(
                'Video source returned no frame', throttle_duration_sec=5.0
            )
            return

        msg = self.bridge.cv2_to_imgmsg(frame, encoding='bgr8')
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'camera'
        self.publisher.publish(msg)

    def destroy_node(self):
        self.capture.release()
        super().destroy_node()


def main():
    rclpy.init()
    node = VideoSource()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
