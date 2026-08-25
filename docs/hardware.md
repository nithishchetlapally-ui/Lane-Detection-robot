# Steering and Motor Control

You have the following files: `i2c.py`, `pwm.py`, `servo.py`, `motor.py`. Import from these directly.

---

## 0. MCU Reset (required at startup)

The hat's microcontroller can get stuck after a previous run. Reset it before doing anything else:

```python
import RPi.GPIO as GPIO
import time

GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)
GPIO.setup(5, GPIO.OUT)
GPIO.output(5, GPIO.LOW)
time.sleep(0.01)
GPIO.output(5, GPIO.HIGH)
time.sleep(0.2)
```

Without this, steering and motors may not respond.

---

## 1. Steering

```python
from servo import Steering

steering = Steering(pw_left=1200, pw_center=1900, pw_right=2450)
steering.angle(0)    # straight
steering.angle(-20)  # left
steering.angle(15)   # right
```

- Range: **-30 (left) to +30 (right)**, 0 = straight
- The three pulse width values may differ per car
- Run `find_center.py` to calibrate if needed

---

## 2. Motors

```python
from motor import Motor

left  = Motor("D4", "P13")
right = Motor("D5", "P12", reversed=True)

left.speed(50)
right.speed(50)
```

- Range: **-100 to +100** (positive = forward, negative = reverse)
- `speed(100)` = 50% actual power by default (cars stay on tables)
- If a motor spins the wrong way: add or remove `reversed=True`
- Full power: call `.ludicrous(True)` first
- Stop: `.stop()`

---

## 3. `drive.py` Skeleton

```python
import RPi.GPIO as GPIO
import time

# --- Reset MCU (required once at startup) ---
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)
GPIO.setup(5, GPIO.OUT)
GPIO.output(5, GPIO.LOW)
time.sleep(0.01)
GPIO.output(5, GPIO.HIGH)
time.sleep(0.2)

from servo import Steering
from motor import Motor
import cv2
import numpy as np

# --- Hardware setup ---
steering = Steering(pw_left=1200, pw_center=1900, pw_right=2450)
left     = Motor("D4", "P13")
right    = Motor("D5", "P12", reversed=True)

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)

DRIVE_SPEED = 50

try:
    left.speed(DRIVE_SPEED)
    right.speed(DRIVE_SPEED)

    while True:
        ret, frame = cap.read()
        if not ret:
            continue
        frame = cv2.flip(frame, -1)  # camera is mounted upside down

        # -----------------------------------------
        # YOUR CODE HERE:
        # - process frame (BGR -> HSV, mask, Canny)
        # - detect lines (Hough)
        # - calculate a steering angle
        #   steering expects: -30 (left) to +30 (right)
        # -----------------------------------------
        servo_angle = 0  # replace with your calculation

        steering.angle(servo_angle)

except KeyboardInterrupt:
    left.stop()
    right.stop()
    cap.release()
```

---

## 4. Calibration

Before first use on each car:

1. **Press the physical zero button** on the robot hat to reset the servo center
2. Run `python find_center.py` to verify or fine-tune the pulse width values
3. Use those values in `Steering(pw_left=..., pw_center=..., pw_right=...)`

After pressing the zero button, the default values (`1200, 1900, 2450`) should work for most cars.

---

## Quick Reference

| What | Import | Method |
|---|---|---|
| Steering | `from servo import Steering` | `.angle(-30 to +30)` |
| Motor | `from motor import Motor` | `.speed(-100 to +100)`, `.stop()`, `.ludicrous(True/False)` |

## Files on the Car

| File | Purpose |
|---|---|
| `i2c.py` | I2C communication (used by pwm.py) |
| `pwm.py` | PWM output (used by servo.py and motor.py) |
| `servo.py` | Servo and Steering control |
| `motor.py` | Motor control with safety scaling |
| `find_center.py` | Calibration tool (run once per car) |
| `smbus2-*.whl` | Auto-installed on first run |
