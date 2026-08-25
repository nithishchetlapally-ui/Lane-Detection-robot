"""
Camera angle calibration.
Takes a photo, saves it, lets you adjust pan/tilt, repeat.
View the saved image over SMB to check the angle.
"""
import RPi.GPIO as GPIO
import time

GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)
GPIO.setup(5, GPIO.OUT)
GPIO.output(5, GPIO.LOW)
time.sleep(0.01)
GPIO.output(5, GPIO.HIGH)
time.sleep(0.2)

import cv2
from servo import Servo

cam_pan = Servo("P0")
cam_tilt = Servo("P1")

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)

pan_val = 0
tilt_val = 0

cam_pan.angle(pan_val)
cam_tilt.angle(tilt_val)

print("=== CAMERA CALIBRATION ===")
print("Commands:")
print("  p <value>  set pan  (e.g. p 10, p -5)")
print("  t <value>  set tilt (e.g. t 20, t -10)")
print("  s          take and save snapshot")
print("  q          quit")
print()
print(f"Starting at pan={pan_val}, tilt={tilt_val}")
print()

shot = 0

while True:
    cmd = input("> ").strip().lower()

    if cmd == "q":
        break
    elif cmd == "s":
        ret, frame = cap.read()
        if ret:
            frame = cv2.flip(frame, -1)  # camera is mounted upside down
            shot += 1
            filename = f"cam_check_{shot}.jpg"
            cv2.imwrite(filename, frame)
            print(f"  Saved {filename} (pan={pan_val}, tilt={tilt_val})")
        else:
            print("  Camera read failed")
    elif cmd.startswith("p "):
        try:
            pan_val = int(cmd[2:])
            cam_pan.angle(pan_val)
            print(f"  Pan set to {pan_val}")
        except ValueError:
            print("  Usage: p <number>")
    elif cmd.startswith("t "):
        try:
            tilt_val = int(cmd[2:])
            cam_tilt.angle(tilt_val)
            print(f"  Tilt set to {tilt_val}")
        except ValueError:
            print("  Usage: t <number>")
    else:
        print("  Unknown command. Use p, t, s, or q")

cap.release()
print()
print(f"Final values: pan={pan_val}, tilt={tilt_val}")
