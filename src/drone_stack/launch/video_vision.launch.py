from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument(
            'source',
            default_value='',
            description='Video file, RTSP URL, or numeric V4L2 camera index',
        ),
        DeclareLaunchArgument(
            'model',
            default_value='',
            description='Optional Ultralytics YOLO model path',
        ),
        Node(
            package='drone_stack',
            executable='video_source',
            name='video_source',
            parameters=[
                {'source': LaunchConfiguration('source')},
                {'fps': 30.0},
                {'loop': True},
            ],
        ),
        Node(
            package='drone_stack',
            executable='vision_node',
            name='vision_node',
            parameters=[{'model_path': LaunchConfiguration('model')}],
        ),
    ])
