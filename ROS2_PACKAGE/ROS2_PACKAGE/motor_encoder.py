import time
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from gpiozero import PWMOutputDevice
from .encoder import EncoderReader
# ขอพุชหน่อย

# -------------ดูก่อน----------------

class MotorNode(Node):
    def __init__(self, pwm_pin, enc_a, enc_b):
        super().__init__('motor_node')
        self.motor = PWMOutputDevice(pwm_pin)
        self.encoder = EncoderReader(enc_a, enc_b, steps_per_rev=20, name="motor_encoder")

        self.kp = 0.01
        self.ki = 0.0
        self.kd = 0.001
        self.target_velocity = 0.0
        self.e_prev = 0.0
        self.ei = 0.0
        self.last_time = time.time()

        self.sub = self.create_subscription(
            Twist, '/cmd_vel', self.cmd_callback, 10
        )

        self.pub = self.create_publisher(Twist, '/encoder_feedback', 10)

        self.timer = self.create_timer(0.02, self.update)

    def cmd_callback(self, msg: Twist):
        self.target_velocity = msg.linear.x

    def update(self):
        now = time.time()
        dt = now - self.last_time if self.last_time else 1e-3

        vel = self.encoder.get_velocity()

        e = self.target_velocity - vel
        self.ei += e * dt
        de = (e - self.e_prev) / dt if dt > 0 else 0.0

        u = self.kp * e + self.ki * self.ei + self.kd * de

        pwm_val = min(max(abs(u), 0.0), 1.0)
        self.motor.value = pwm_val

        self.e_prev = e
        self.last_time = now

        msg = Twist()
        msg.linear.x = float(vel) 
        msg.angular.z = float(self.encoder.get_rpm())
        self.pub.publish(msg)
