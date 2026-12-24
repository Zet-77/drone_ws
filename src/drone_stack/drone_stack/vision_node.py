import rclpy
import cv2
from cv_bridge import CvBridge
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String


class VisionNode(Node):
    def __init__(self):
        super().__init__('vision_node')
        self.bridge = CvBridge()
        self.model_path = self.declare_parameter(
            'model_path', ''
        ).value
        self.min_confidence = float(self.declare_parameter(
            'min_confidence', 0.35
        ).value)
        self.allowed_classes = set(self.declare_parameter(
            'allowed_classes',
            [
                'person',
                'bicycle',
                'car',
                'motorcycle',
                'bus',
                'truck',
            ],
        ).value)
        self.model = None
        if self.model_path:
            try:
                from ultralytics import YOLO
                self.model = YOLO(self.model_path)
            except Exception as exc:
                self.get_logger().error(f'Could not load vision model: {exc}')
        self.create_subscription(Image, 'camera/image_raw', self.image_callback, 10)
        self.detection_pub = self.create_publisher(String, 'vision/detections', 10)
        self.annotated_pub = self.create_publisher(
            Image, 'camera/image_annotated', 10
        )

    def image_callback(self, msg):
        detection = String()
        if self.model is None:
            detection.data = f'image:{msg.width}x{msg.height}:model=not_configured'
        else:
            try:
                frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
                result = self.model.predict(frame, verbose=False)[0]
                names = result.names
                detections = []
                for box in result.boxes:
                    confidence = float(box.conf[0])
                    class_id = int(box.cls[0])
                    class_name = names[class_id]
                    if (
                        class_name in self.allowed_classes
                        and confidence >= self.min_confidence
                    ):
                        detections.append(f'{class_name}:{confidence:.2f}')
                        x1, y1, x2, y2 = map(
                            int, box.xyxy[0].tolist()
                        )
                        cv2.rectangle(
                            frame,
                            (x1, y1),
                            (x2, y2),
                            (0, 255, 0),
                            2,
                        )
                        cv2.putText(
                            frame,
                            f'{class_name} {confidence:.2f}',
                            (x1, max(20, y1 - 8)),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.6,
                            (0, 255, 0),
                            2,
                            cv2.LINE_AA,
                        )
                detection.data = ','.join(detections) if detections else 'none'
                annotated = self.bridge.cv2_to_imgmsg(
                    frame, encoding='bgr8'
                )
                annotated.header = msg.header
                self.annotated_pub.publish(annotated)
            except Exception as exc:
                self.get_logger().error(f'Vision inference failed: {exc}')
                detection.data = 'error'
        self.detection_pub.publish(detection)


def main():
    rclpy.init()
    node = VisionNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
