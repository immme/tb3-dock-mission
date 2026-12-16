"""시뮬 지도 위치 도킹: TB3 Nav2를 이 패키지의 설정과 시뮬 지도로 켠다.

Gazebo는 따로 켠다:
  ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    pkg = get_package_share_directory('tb3_dock_mission')
    tb3_nav = get_package_share_directory('turtlebot3_navigation2')

    nav2 = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(tb3_nav, 'launch', 'navigation2.launch.py')),
        launch_arguments={
            'use_sim_time': 'True',
            'map': LaunchConfiguration('map'),
            'params_file': LaunchConfiguration('params_file')}.items(),
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            'map',
            default_value=os.path.join(pkg, 'maps', 'tb3_world.yaml')),
        DeclareLaunchArgument(
            'params_file',
            default_value=os.path.join(pkg, 'config', 'nav2_burger_sim_dock.yaml')),
        nav2])
