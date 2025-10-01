#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import sys, select, termios, tty
import time

# ขอพุชหน่อย

class KeyboardControl(Node):
    def __init__(self):
        super().__init__("KeyboardControl")
        self.publisher_ = self.create_publisher(Twist, '/cmd_vel', 10)
        self.twist = Twist()

        self.fd = sys.stdin.fileno()
        self.old_settings = termios.tcgetattr(self.fd)
        tty.setcbreak(self.fd)

    def get_key(self, timeout=0.1):
        rlist, _, _ = select.select([sys.stdin], [], [], timeout)
        if rlist:
            return sys.stdin.read(1)
        return None

    def run(self):
        try:
            print("Control your robot with keys: w/s/a/d, q to quit")
            while rclpy.ok():
                key = self.get_key()

                # ----------------
                if key == 'e':
                    self.mode = "auto"
                    msg = String()
                    msg.data = "auto"
                    self.mode_pub.publish(msg)
                    self.get_logger().info("Switched to AUTO mode")
                    continue
                # ----------------

                self.twist.linear.x = 0.0
                self.twist.angular.z = 0.0
                action = "Stop"

                if key == "w":
                    self.twist.linear.x = 0.2
                    action = "Forward"
                elif key == "s":
                    self.twist.linear.x = -0.2
                    action = "Backward"
                elif key == "a":
                    self.twist.angular.z = 0.2
                    action = "Left"
                elif key == "d":
                    self.twist.angular.z = -0.2
                    action = "Right"
                elif key == "q":
                    print("Exiting...")
                    break 

                self.publisher_.publish(self.twist)
                
                self.get_logger().info(
                    f"Action: {action}, Linear={self.twist.linear.x:.2f}, Angular={self.twist.angular.z:.2f}"
                )

                print(f"\rAction: {action} | Linear: {self.twist.linear.x:.2f} | Angular: {self.twist.angular.z:.2f}", end="")

                rclpy.spin_once(self, timeout_sec=0.05)
        finally:
            termios.tcsetattr(self.fd, termios.TCSADRAIN, self.old_settings)
            print("\nKeyboardControl stopped.")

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

if __name__ == "__main__":
    main()
