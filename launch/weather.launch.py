from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='weather_package',
            executable='wind_speed_node',
            name='wind_speed_sensor_node', 
            output='screen',
            respawn=True,
            respawn_delay=5.0,
        ),
        Node(
            package='weather_package',
            executable='pressure_node',
            name='air_pressure_sensor_node', 
            output='screen',
            respawn=True,
            respawn_delay=5.0,
        ),
    ])
