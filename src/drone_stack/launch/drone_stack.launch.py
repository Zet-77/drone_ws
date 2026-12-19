from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package='drone_stack',
            executable='link_guard',
            name='link_guard',
            parameters=[{'heartbeat_timeout_s': 3.0}],
        ),
        Node(
            package='drone_stack',
            executable='mission_supervisor',
            name='mission_supervisor',
        ),
        Node(
            package='drone_stack',
            executable='vision_node',
            name='vision_node',
        ),
    ])
