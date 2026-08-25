#!/usr/bin/env python3
from pwm import PWM


def mapping(x, in_min, in_max, out_min, out_max):
    return (x - in_min) * (out_max - out_min) / (in_max - in_min) + out_min


class Servo(PWM):
    """Servo motor class"""
    MAX_PW = 2500
    MIN_PW = 500
    FREQ = 50
    PERIOD = 4095

    def __init__(self, channel, address=None, *args, **kwargs):
        """
        Initialize the servo motor class

        :param channel: PWM channel number(0-14/P0-P14)
        :type channel: int/str
        """
        super().__init__(channel, address, *args, **kwargs)
        self.period(self.PERIOD)
        prescaler = self.CLOCK / self.FREQ / self.PERIOD
        self.prescaler(prescaler)

    def angle(self, angle):
        """
        Set the angle of the servo motor

        :param angle: angle(-180~180)
        :type angle: float
        """
        if not (isinstance(angle, int) or isinstance(angle, float)):
            raise ValueError(
                "Angle value should be int or float value, not %s" % type(angle))
        if angle < -180:
            angle = -180
        if angle > 180:
            angle = 180
        self._debug(f"Set angle to: {angle}")
        pulse_width_time = mapping(angle, -180, 180, self.MIN_PW, self.MAX_PW)
        self._debug(f"Pulse width: {pulse_width_time}")
        self.pulse_width_time(pulse_width_time)

    def pulse_width_time(self, pulse_width_time):
        """
        Set the pulse width of the servo motor

        :param pulse_width_time: pulse width time(500~2500)
        :type pulse_width_time: float
        """
        if pulse_width_time > self.MAX_PW:
            pulse_width_time = self.MAX_PW
        if pulse_width_time < self.MIN_PW:
            pulse_width_time = self.MIN_PW

        pwr = pulse_width_time / 20000
        self._debug(f"pulse width rate: {pwr}")
        value = int(pwr * self.PERIOD)
        self._debug(f"pulse width value: {value}")
        self.pulse_width(value)


class Steering:
    """
    Front wheel steering with per-car calibration.

    Calibrate with test_pulse.py to find three values:
        pw_left:     pulse width at full left
        pw_center:   pulse width when wheels are straight
        pw_right:    pulse width at full right

    Usage:
        steering = Steering(pw_left=1850, pw_center=2300, pw_right=2450)
        steering.angle(0)    # straight
        steering.angle(-30)  # full left
        steering.angle(30)   # full right
    """
    DIR_MIN = -30
    DIR_MAX = 30

    def __init__(self, channel="P2", pw_left=1200, pw_center=1900, pw_right=2450):
        self._servo = Servo(channel)
        self._pw_left = pw_left
        self._pw_center = pw_center
        self._pw_right = pw_right

    def angle(self, value):
        """
        Set steering angle.

        :param value: -30 (left) to +30 (right), 0 = straight
        :type value: int or float
        """
        value = max(self.DIR_MIN, min(self.DIR_MAX, value))

        if value < 0:
            # map -30..0 to pw_left..pw_center
            pw = mapping(value, self.DIR_MIN, 0, self._pw_left, self._pw_center)
        else:
            # map 0..+30 to pw_center..pw_right
            pw = mapping(value, 0, self.DIR_MAX, self._pw_center, self._pw_right)

        self._servo.pulse_width_time(pw)
