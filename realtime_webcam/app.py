from flask import Flask, render_template, Response
from flask_socketio import SocketIO
import cv2
from ultralytics import YOLO
import math
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray

# ขอพุชหน่อย


def get_camera_safe(preferred_index=1, fallback_index=0, width=640, height=480):
    backends = [cv2.CAP_DSHOW, cv2.CAP_MSMF, cv2.CAP_VFW]
    for idx in [preferred_index, fallback_index]:
        for backend in backends:
            cap = cv2.VideoCapture(idx, backend)
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
            cap.set(cv2.CAP_PROP_FPS, 30)

            for _ in range(30):
                cap.read()

            ret, _ = cap.read()
            if ret:
                print(f"Using camera index {idx} with backend {backend}")
                return cap
            else:
                cap.release()
    raise RuntimeError("ไม่สามารถเปิดกล้องได้ทั้ง preferred และ fallback index")

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

model = YOLO("models/best.pt")

cap = get_camera_safe(preferred_index=1, fallback_index=0, width=640, height=480)

def gen_frames():
    while True:
        ret, frame = cap.read()
        if not ret:
            continue

        KNOWN_WIDTH = 2.0 
        FOCAL_LENGTH = 1080.0 
        CAMERA_FOV = 90.0

        frame_h, frame_w = frame.shape[:2]
        frame_center_x = frame_w / 2

        results = model(frame)[0]

        if hasattr(results, 'boxes'):
            for result in results:
                for box in result.boxes:
                    x1, y1, x2, y2 = box.xyxy[0].tolist()
                    confidence = float(box.conf[0])
                    cls = int(box.cls[0])

                    if confidence > 0.5:
                        obj_center_x = (x1 + x2) / 2
                        obj_width_px = (x2 - x1)

                        distance = (KNOWN_WIDTH * FOCAL_LENGTH) / obj_width_px
                        angle = ((obj_center_x - frame_center_x) / frame_w) * CAMERA_FOV
                        # สส่งค่าออกเป็นอีเว้นsocket
                        socketio.emit("yolo_data", {"distance": distance, "angle": angle})

                        label = f"{model.names[cls]} {confidence:.2f} D:{distance:.1f}cm θ:{angle:.1f}°"
                        cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
                        cv2.putText(frame, label, (int(x1), int(y1) - 10),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video')
def video():
    return Response(gen_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=5000, debug=False)
