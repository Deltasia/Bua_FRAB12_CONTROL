import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray
import cv2
from ultralytics import YOLO
import math
# ขอพุชหน่อย
# -------มึนโว้ย--------------

class YoloNode(Node):
    def __init__(self):
        super().__init__('yolo_node')
        self.publisher_ = self.create_publisher(Float32MultiArray, 'yolo/target', 10)

        self.model = YOLO("best.pt")
        # self.cap = cv2.VideoCapture(0)

        # ---------กันกล้องเอ๋อ---------
        def get_camera_safe(preferred_index=1, fallback_index=0, width=640, height=480):
            backends = [cv2.CAP_DSHOW, cv2.CAP_MSMF, cv2.CAP_VFW]
            for idx in [preferred_index, fallback_index]:
                for backend in backends:
                    cap = cv2.VideoCapture(idx, backend)
                    cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
                    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
                    cap.set(cv2.CAP_PROP_FPS, 30)

                    for _ in range(10):
                        cap.read()

                    ret, _ = cap.read()
                    if ret:
                        print(f"Using camera index {idx} with backend {backend}")
                        return cap
                    else:
                        cap.release()
            raise RuntimeError("ไม่สามารถเปิดกล้องได้ทั้ง preferred และ fallback index")
        self.cap = get_camera_safe(preferred_index=1, fallback_index=0, width=640, height=480)
        # ---------กันกล้องเอ๋อ---------

        self.timer = self.create_timer(0.1, self.detect_callback)  # 10 Hz

        self.KNOWN_WIDTH = 2.0
        self.FOCAL_LENGTH = 1080.0
        self.CAMERA_FOV = 90.0

    def detect_callback(self):
        ret, frame = self.cap.read()
        if not ret:
            return

        frame_h, frame_w = frame.shape[:2]
        frame_center_x = frame_w / 2

        results = self.model(frame)[0]

        if results.boxes is not None:
            for box in results.boxes:
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                confidence = float(box.conf[0])
                if confidence > 0.5:
                    obj_center_x = (x1 + x2) / 2
                    obj_width_px = (x2 - x1)
                    distance = (self.KNOWN_WIDTH * self.FOCAL_LENGTH) / obj_width_px
                    angle = ((obj_center_x - frame_center_x) / frame_w) * self.CAMERA_FOV

                    msg = Float32MultiArray()
                    msg.data = [distance, angle]
                    self.publisher_.publish(msg)
                    self.get_logger().info(f"YOLO Target: D={distance:.1f}cm θ={angle:.1f}")
                    break

def main(args=None):
    rclpy.init(args=args)
    node = YoloNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
