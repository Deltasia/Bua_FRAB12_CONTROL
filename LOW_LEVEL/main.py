# import time
# import threading
# from gpiozero import PWMOutputDevice, RotaryEncoder

# class MotorWithEncoder:
#     def __init__(self, pwm_pin, enc_a, enc_b, name="motor"):
#         self.motor = PWMOutputDevice(pwm_pin)
#         self.encoder = RotaryEncoder(a=enc_a, b=enc_b, max_steps=0)
#         self.target_ticks = 0
#         self.name = name

#         self.kp = 0.01
#         self.ki = 0.0
#         self.kd = 0.0

#         self.eprev = 0
#         self.ei = 0
#         self.last_time = time.time()

#         self.running = True
#         self.thread = threading.Thread(target=self._loop)
#         self.thread.start()

#     def set_target(self, ticks: int):
#         self.target_ticks = ticks

#     def _loop(self):
#         while self.running:
#             self.update()
#             time.sleep(0.02)

#     def update(self):
#         pos = self.encoder.steps
#         e = self.target_ticks - pos
#         now = time.time()
#         dt = now - self.last_time if self.last_time else 1e-3

#         de = (e - self.eprev) / dt
#         self.ei += e * dt
#         u = self.kp * e + self.kd * de + self.ki * self.ei

#         pwm_val = min(max(abs(u), 0.0), 1.0)
#         self.motor.value = pwm_val

#         self.eprev = e
#         self.last_time = now

#     def stop(self):
#         self.running = False
#         self.thread.join()
#         self.motor.off()