import time
from gpiozero import RotaryEncoder
# ขอพุชหน่อย

# --------------ดูก่อน----------------

class EncoderReader:
    def __init__(self, enc_a, enc_b, steps_per_rev=20, name="encoder"):
        self.encoder = RotaryEncoder(a=enc_a, b=enc_b, max_steps=0)
        self.name = name
        self.steps_per_rev = steps_per_rev
        self.last_time = time.time()
        self.last_steps = 0
        self.velocity = 0.0  # steps/sec

    def get_position(self):
        return self.encoder.steps

    def get_velocity(self):
        """ return velocity in steps/sec """
        now = time.time()
        dt = now - self.last_time if self.last_time else 1e-3
        steps = self.encoder.steps
        delta = steps - self.last_steps

        self.velocity = delta / dt if dt > 0 else 0.0

        self.last_steps = steps
        self.last_time = now
        return self.velocity

    def get_rpm(self):
        """ convert steps/sec → rpm """
        vel = self.get_velocity()  # steps/sec
        rps = vel / self.steps_per_rev
        return rps * 60.0
