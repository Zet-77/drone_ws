import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from std_msgs.msg import Bool, String


class MissionSupervisor(Node):
    def __init__(self):
        super().__init__('mission_supervisor')
        self.link_trusted = True
        self.phase = 'standby'
        self.target_class = self.declare_parameter(
            'target_class', 'person'
        ).value
        self.create_subscription(Bool, 'link/trusted', self.link_callback, 10)
        self.create_subscription(
            String, 'vision/detections', self.detection_callback, 10
        )
        self.cmd_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.status_pub = self.create_publisher(String, 'mission/status', 10)
        self.timer = self.create_timer(1.0, self.update)

    def link_callback(self, msg):
        if not msg.data and self.link_trusted:
            self.phase = 'safe_return'
            self.get_logger().warn('Untrusted link: switching to safe-return')
        elif msg.data and self.phase == 'safe_return':
            self.phase = 'standby'
        self.link_trusted = msg.data

    def detection_callback(self, msg):
        """Реагируем на то, что увидел vision_node."""
        if not self.link_trusted:
            return
        if self.target_class in msg.data:
            if self.phase != 'track':
                self.phase = 'track'
                self.get_logger().info(f'Цель обнаружена: {msg.data}')
        elif self.phase == 'track':
            self.phase = 'standby'
            self.get_logger().info('Цель потеряна: возврат в standby')

    def update(self):
        cmd = Twist()
        status = String()
        if not self.link_trusted:
            self.phase = 'safe_return'
            cmd.linear.x = 0.0
            status.data = 'safe_return: hover and hold'
        else:
            status.data = self.phase
        self.status_pub.publish(status)
        self.cmd_pub.publish(cmd)


def main():
    rclpy.init()
    node = MissionSupervisor()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
