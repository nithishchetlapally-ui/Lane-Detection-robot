import RPi.GPIO as GPIO
from pwm import PWM

GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

# GPIO mapping for the motor direction pins
_PIN_MAP = {
    "D4": 23,
    "D5": 24,
}


class Motor:
    """
    Motor control with built-in safety scaling.

    Default mode:   speed(100) = 50% actual motor power
    Ludicrous mode: speed(100) = 100% actual motor power

    Speed range: -100 to +100
        Positive = forward
        Negative = reverse

    If the motor spins the wrong way, set reversed=True.
    """

    def __init__(self, dir_pin, pwm_pin, reversed=False):
        gpio_num = _PIN_MAP.get(dir_pin)
        if gpio_num is None:
            raise ValueError(
                f"Unknown direction pin '{dir_pin}'. "
                f"Must be one of: {list(_PIN_MAP.keys())}"
            )
        self._gpio_num = gpio_num
        GPIO.setup(self._gpio_num, GPIO.OUT)
        self._pwm = PWM(pwm_pin)
        self._pwm.period(4095)
        self._pwm.prescaler(10)
        self._reversed = reversed
        self._ludicrous = False

    def ludicrous(self, enable=True):
        """Enable or disable ludicrous mode (1:1 speed mapping)."""
        self._ludicrous = enable

    def speed(self, value):
        """
        Set motor speed.

        :param value: -100 to +100 (positive = forward, negative = reverse)
        :type value: int or float
        """
        value = max(-100, min(100, value))

        forward = value >= 0
        if self._reversed:
            forward = not forward

        if forward:
            GPIO.output(self._gpio_num, GPIO.LOW)
        else:
            GPIO.output(self._gpio_num, GPIO.HIGH)

        if self._ludicrous:
            pwm_value = abs(value)
        else:
            pwm_value = abs(value) * 0.5

        self._pwm.pulse_width_percent(pwm_value)

    def stop(self):
        """Stop the motor."""
        self._pwm.pulse_width_percent(0)
