from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        # Node ควบคุมจากคีย์บอร์ด
        Node(
            package='keyboard_control',
            executable='keyboard_control',
            name='keyboard_control',
            output='screen'
        ),

        # Node PID + encoder
        Node(
            package='motor_with_encoder',
            executable='motor_pid',
            name='motor_pid',
            output='screen'
        ),

        # Node encoder (ถ้าแยกเป็นไฟล์เฉพาะ)
        Node(
            package='motor_with_encoder',
            executable='encoder_node',
            name='encoder_node',
            output='screen'
        )
    ])
