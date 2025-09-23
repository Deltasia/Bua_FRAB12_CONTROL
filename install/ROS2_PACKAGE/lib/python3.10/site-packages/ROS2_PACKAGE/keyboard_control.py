#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from gpiozero import Button

class KeyboardControl(Node):
    def __init__(self):
        super().__init__("keyboard_control")
        self.publisher_ = self.create_publisher(Twist, '/cmd_vel', 10)
        self.Twist = Twist()

        self.btnF = Botton(1)
        self.btnR = Botton(2)
        self.btnB = Botton(3)
        self.btnL = Botton(4)

    def run(self):
        while rclpy.ok():
            if self.btnF.is_pressed:
                self.twist.linear.x = 0.2
                self.twist.angular.z = 0.0
            elif self.btnR.is_pressed:
                self.twist.linear.x = 0.0
                self.twist.angular.z = -0.2
            elif self.btnB.is_pressed:
                self.twist.linear.x = -0.2
                self.twist.angular.z = 0.0
            elif self.btnL.is_pressed:
                self.twist.linear.x = 0.0
                self.twist.angular.z = 0.2
            else :
                self.twist.linear.x = 0.0
                self.twist.angular.z = 0.0
            
            self.publisher_.publish(self.twist)

def main(args=None):
    rclpy.init(args=args)
    node = KeyboardControl()
    try:
        node.run()
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()