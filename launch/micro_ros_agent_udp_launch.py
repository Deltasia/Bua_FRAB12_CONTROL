# from launch import LaunchDescription
# from launch.actions import DeclareLaunchArgument
# from launch.substitutions import LaunchConfiguration
# from launch_ros.actions import Node

# def generate_launch_description():
#     # กำหนด argument สำหรับ ip และ port เพื่อให้แก้ได้ง่าย
#     udp_ip_arg = DeclareLaunchArgument(
#         'udp_ip',
#         default_value='172.19.150.189',
#         description='UDP IP address of the micro-ROS Agent'
#     )
#     udp_port_arg = DeclareLaunchArgument(
#         'udp_port',
#         default_value='8888',
#         description='UDP port of the micro-ROS Agent'
#     )

#     udp_ip = LaunchConfiguration('udp_ip')
#     udp_port = LaunchConfiguration('udp_port')

#     micro_ros_agent_node = Node(
#         package='micro_ros_agent',
#         executable='micro_ros_agent',
#         arguments=['udp4', '--port', udp_port, '--address', udp_ip],
#         output='screen'
#     )

#     return LaunchDescription([
#         udp_ip_arg,
#         udp_port_arg,
#         micro_ros_agent_node
#     ])
