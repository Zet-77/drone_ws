from setuptools import find_packages, setup

package_name = 'drone_stack'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', ['launch/drone_stack.launch.py']),
        ('share/' + package_name + '/launch', ['launch/video_vision.launch.py']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='barbarosa',
    maintainer_email='barbarosa@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'mission_supervisor = drone_stack.mission_supervisor:main',
            'link_guard = drone_stack.link_guard:main',
            'vision_node = drone_stack.vision_node:main',
            'video_source = drone_stack.video_source:main',
        ],
    },
)
