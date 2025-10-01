#!/usr/bin/env python3
# ขอพุชหน่อย
# ----------------ดูก่อน----------------

# import rclpy
# from rclpy.node import Node
# from geometry_msgs.msg import Twist
# from gpiozero import PWMOutputDevice

# # อาจจะยังน้า

# class MotorWithEncoder:
#     def __init__(self, pwm_pin: int, enc_a: int, enc_b: int, name="motor"):
#         self.motor = PWMOutputDevice(pwm_pin)
#         self.enc_a = enc_a
#         self.enc_b = enc_b
#         self.name = name
#         self.target = 0

#     def set_target(self, value: int):
#         """ ตั้งค่า target speed (-1000 ถึง 1000) """
#         self.target = value
#         pwm_value = abs(value) / 1000.0   # แปลงกลับเป็น 0.0–1.0
#         self.motor.value = pwm_value

# class KeyConSub(Node):
#     def __init__(self):
#         super().__init__('key_con_sub')
#         self.subscription = self.create_subscription(
#             Twist,
#             '/cmd_vel',
#             self.listener_callback,
#             10
#         )
#         self.subscription

#         self.motor_left = MotorWithEncoder(pwm_pin=17, enc_a=5, enc_b=6, name="left")
#         self.motor_right = MotorWithEncoder(pwm_pin=18, enc_a=13, enc_b=19, name="right")

#     def listener_callback(self, msg: Twist):
#         v = msg.linear.x
#         w = msg.angular.z

#         v_left = max(min(v - w, 1.0), -1.0)
#         v_right = max(min(v + w, 1.0), -1.0)

#         self.motor_left.set_target(int(v_left * 1000))
#         self.motor_right.set_target(int(v_right * 1000))

#         self.get_logger().info(f"Target L={v_left:.2f}, R={v_right:.2f}")


# # class KeyConSub(Node):
# #     def __init__(self):
# #         super().__init__('key_con_sub')
# #         self.subscription = self.create_subscription(
# #             Twist,
# #             'cmd_move',
# #             self.listener_callback,
# #             10
# #         )
# #         self.subscription

# #         # self.motor_left = PWMOutputDevice(17)
# #         # self.motor_right = PWMOutputDevice(18)

# #         self.motor_left = MotorWithEncoder(pwm_pin=17, enc_a=5, enc_b=6, name="left")
# #         self.motor_right = MotorWithEncoder(pwm_pin=18, enc_a=13, enc_b=19, name="right")

# #     def listener_callback(self, msg: Twist):
# #         v = msg.linear.x
# #         w = msg.angular.z

# #         v_left  = v - w
# #         v_right = v + w

# #         v_left  = max(min(v_left,  1.0), -1.0)
# #         v_right = max(min(v_right, 1.0), -1.0)

# #         # self.motor_left.value  = abs(v_left)
# #         # self.motor_right.value = abs(v_right)
# #         # self.get_logger().info(f"Motor L={v_left:.2f}, R={v_right:.2f}")

# #         self.motor_left.set_target(int(v_left * 1000))
# #         self.motor_right.set_target(int(v_right * 1000))

# #         self.get_logger().info(f"Target L={v_left:.2f}, R={v_right:.2f}")

# def main(args=None):
#     rclpy.init(args=args)
#     node = KeyConSub()
#     try:
#         rclpy.spin(node)
#     except KeyboardInterrupt:
#         pass
#     finally:
#         node.destroy_node()
#         rclpy.shutdown()

# if __name__ == '__main__':
#     main()

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import Float32MultiArray

class AutoControlNode(Node):
    def __init__(self):
        super().__init__('auto_control_node')
        self.subscription = self.create_subscription(
            Float32MultiArray, 'yolo/target', self.listener_callback, 10)
        self.publisher_ = self.create_publisher(Twist, 'cmd_vel', 10)

        # PID params
        self.kp_dist = 0.01
        self.kp_angle = 0.05
        self.target_distance = 30.0  # cm

    def listener_callback(self, msg):
        if len(msg.data) < 2:
            return
        distance, angle = msg.data
        twist = Twist()

        error_dist = distance - self.target_distance
        error_angle = angle

        twist.linear.x = self.kp_dist * error_dist
        twist.angular.z = -self.kp_angle * error_angle

        self.publisher_.publish(twist)
        self.get_logger().info(f"AUTO CMD: linear={twist.linear.x:.2f}, angular={twist.angular.z:.2f}")

def main(args=None):
    rclpy.init(args=args)
    node = AutoControlNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
