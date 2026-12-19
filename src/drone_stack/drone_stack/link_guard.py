import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool, String


class LinkGuard(Node):
    def __init__(self):
        super().__init__('link_guard')
        self.last_authenticated = self.get_clock().now()
        self.timeout = self.declare_parameter('heartbeat_timeout_s', 3.0).value
        self.create_subscription(String, 'link/heartbeat', self.heartbeat_callback, 10)
        self.trusted_pub = self.create_publisher(Bool, 'link/trusted', 10)
        self.create_timer(0.5, self.check_link)

    def heartbeat_callback(self, msg):
        # Prototype hook: replace with verified signature, replay protection,
        # and session authentication from the real radio transport.
        if msg.data == 'authenticated':
            self.last_authenticated = self.get_clock().now()

    def check_link(self):
        age = (self.get_clock().now() - self.last_authenticated).nanoseconds / 1e9
        trusted = age <= self.timeout
        self.trusted_pub.publish(Bool(data=trusted))
        if not trusted:
            self.get_logger().warn('Authenticated heartbeat lost', throttle_duration_sec=5.0)


def main():
    rclpy.init()
    node = LinkGuard()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
