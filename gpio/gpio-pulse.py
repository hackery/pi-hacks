#!/usr/bin/python
# Pulse an LED using PWM

import RPi.GPIO as GPIO
import time
import os

# GPIO18 PWM0 output
channel=18
brightness=0
step=1

GPIO.setmode(GPIO.BCM)
GPIO.setup(channel, GPIO.OUT)
pwm = GPIO.PWM(channel, 1000)
pwm.start(brightness)

while True:
    brightness = (brightness + step) % 100
    if brightness == 0:
        step = -step
    else:
        pwm.ChangeDutyCycle(brightness)
    time.sleep(.01)
