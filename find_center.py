"""
Calibrate steering for your car.
Sweeps pulse widths, asks for three values, tests the result.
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

from servo import Servo, Steering

s = Servo("P2")

print("=== CALIBRATION ===")
print("Sweeping pulse width from 500 to 2500...")
print("Note three values:")
print("  1. Full LEFT")
print("  2. STRAIGHT")
print("  3. Full RIGHT")
print()

for pw in range(500, 2501, 50):
    s.pulse_width_time(pw)
    print(f"  pw: {pw:4d} us")
    time.sleep(0.3)

print()
pw_left = int(input("Full LEFT pulse width:  "))
pw_center = int(input("STRAIGHT pulse width:   "))
pw_right = int(input("Full RIGHT pulse width: "))

print()
print(f"Your values: pw_left={pw_left}, pw_center={pw_center}, pw_right={pw_right}")
print()
print("Testing Steering with your values...")

st = Steering(pw_left=pw_left, pw_center=pw_center, pw_right=pw_right)

for a in [0, -30, 0, 30, 0, -15, 15, 0]:
    print(f"  steering.angle({a:+d})...")
    st.angle(a)
    time.sleep(1.5)

print()
print("Use in your code:")
print(f"  steering = Steering(pw_left={pw_left}, pw_center={pw_center}, pw_right={pw_right})")
