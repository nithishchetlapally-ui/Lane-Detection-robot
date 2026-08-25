# Lane Detection Robot

A small Raspberry Pi car that watches the road through a camera and steers itself
to stay between the lane lines. No neural network — just classical computer
vision: colour threshold, edge detection, Hough transform, and a bit of
arithmetic to turn two lines into a steering angle.

![Lane detection pipeline: grayscale, edge detection, Hough transform](docs/images/pipeline.png)

## Why classical CV and not a model

I wanted to actually understand what the car was reacting to. With a trained
model, when the car swerves you get to stare at a black box. With Canny and
Hough you can dump the intermediate frames and see exactly which edge it latched
onto which usually a shadow, a floor seam, or the reflection of a ceiling light.
Most of the work on this project was fighting those false positives, and that
debugging is only possible when every stage is inspectable.

It also runs fine on a Pi at 320×240 without a hat full of TOPS.

## How it works

```
camera frame (320x240, flipped — the camera is mounted upside down)
        |
        v
  HSV colour mask   ---> isolate the lane tape by hue/saturation
        |
        v
  Canny edge detect
        |
        v
  region of interest ---> throw away the top half of the frame,
        |                 which is wall, not road
        v
  Hough line segments
        |
        v
  average into one left lane + one right lane
        |
        v
  compute steering angle from the midpoint offset
        |
        v
  clamp to +/-18 deg, smooth over the last 5 frames
        |
        v
  Steering.angle()  ---> servo
```

The smoothing matters more than it looks. Without the rolling average the servo
chatters on every frame where one lane line drops out, and the car weaves down a
straight corridor. Five frames was the point where it stopped weaving without
being so laggy that it cut corners.

The `-18` to `+18` clamp is narrower than the servo's real `-30` to `+30` range.
Full lock at speed just spun the car out.

## Repository layout

| File | What it does |
|---|---|
| `drive_main.ipynb` | The main driving loop — camera, pipeline, steering, motors |
| `lane_detection.py` | **Not committed yet — see below** |
| `servo.py` | `Servo` (raw angle) and `Steering` (calibrated, -30 to +30) |
| `motor.py` | `Motor` with direction pin + PWM, and a safety speed scaler |
| `pwm.py` | PWM channel control over I2C |
| `i2c.py` | I2C wrapper for the robot hat's microcontroller |
| `find_center.py` | Steering calibration - sweeps pulse widths so you can read off left/centre/right |
| `calibrate_camera.py` | Camera pan/tilt calibration - snapshot, adjust, repeat |
| `docs/hardware.md` | Wiring, pin map, and the control API |
| `smbus2-*.whl` | Bundled so the car can install its own dependency with no network |

## Hardware

- Raspberry Pi with a robot hat (motor driver + PWM/servo controller over I2C)
- USB/CSI camera on a pan-tilt servo mount, **mounted upside down** (hence the
  `cv2.flip(frame, -1)` in the driving loop)
- Two DC drive motors on `D4`/`P13` and `D5`/`P12`
- Steering servo on `P2`, camera pan on `P0`, tilt on `P1`

Full pin map and API in [`docs/hardware.md`](docs/hardware.md).

## Running it

```bash
# on the Pi
git clone https://github.com/nithishchetlapally-ui/Lane-Detection-robot.git
cd Lane-Detection-robot
pip install -r requirements.txt

# calibrate once per car
python find_center.py        # note the three pulse-width values
python calibrate_camera.py   # aim the camera at the road, not the ceiling

# then open drive_main.ipynb and run it
```

Put your calibrated values into the `Steering(...)` call:

```python
steering = Steering(pw_left=1200, pw_center=1900, pw_right=2450)
```

## Known issues

Things that are genuinely wrong with this, rather than a list of features:

- **`lane_detection.py` is missing from this repository.** The driving notebook
  imports `CalcAngle` from it, so the car will not run from a fresh clone until
  that module is added. Everything else here is complete.
- **The HSV threshold is hard-coded** (`[81,70,41]` to `[179,255,255]`) and was
  tuned for one room under one set of lights. Change the lighting and the car
  stops seeing the lane. This should be a config file, or better, auto-calibrated
  from a reference frame at startup.
- **No recovery when both lanes are lost.** If the mask returns nothing, the
  angle calculation has no lines to average and the car keeps driving on its last
  steering angle — straight into whatever is in front of it. It needs a
  "stop if no lane for N frames" guard.
- **`steering.angle()` is called twice** per loop iteration in the notebook, with
  the same value. Harmless, but it is leftover debugging.
- **The MCU reset block is copy-pasted** into every entry point instead of living
  in one function. If the reset sequence ever changes, there are four places to
  change it.
- **Speed is fixed** at `DRIVE_SPEED = 80`. The car should slow down in corners;
  right now it takes a tight bend at the same speed as a straight and understeers
  out of the lane.
- **A wheel file is committed** to the repository. That is not normal practice,
  but the car often has no network, and `pip install` from a bundled wheel is
  more reliable than hoping for wifi in a lab.

## What I would do differently

Move the tuning constants out of the code into a YAML file, so recalibrating for
a new room does not mean editing Python. Add a `--debug` flag that writes the
intermediate frames (mask, edges, ROI, detected lines) to disk, because that is
what I ended up doing by hand every single time something went wrong. And turn
the notebook into a proper script with a control loop I can stop cleanly, since
a Jupyter kernel holding the camera open is a nuisance on a headless Pi.

## Licence

MIT - see [LICENSE](LICENSE).
