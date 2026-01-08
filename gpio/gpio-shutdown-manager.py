#!/usr/bin/python

import logging
import RPi.GPIO as GPIO
import time
import os
import subprocess

CHANNEL_PULSE=18 # GPIO18 PWM0 output for pulsing LED
CHANNEL_RESET=23 # GPIO23 input for shutdown button

COMMAND_SHUTDOWN="shutdown -h +1"
COMMAND_SHUTDOWN_RESTART="shutdown -r +1"
COMMAND_SHUTDOWN_NOW="shutdown -h now"
COMMAND_SHUTDOWN_CANCEL="shutdown -c"
COMMAND_SHUTDOWN_SHOW="shutdown --show"
SHUTDOWN_FIND="No scheduled shutdown"

logger = logging.getLogger(__name__)

step = 5
pressed_time = -1

##############################

def ShutdownButton(ch):
    global step, pressed_time
    
    if ch != CHANNEL_RESET:
        return
    
    if not GPIO.input(ch): # pressed
        step = 0
        pressed_time = time.time()
    else: # released
        if time.time() > pressed_time + 10: # hold 10s for "ah, no, I didn't mean it!"
            step = 5
        elif time.time() > pressed_time + 5: # hold 5s for "shutdown now"
            logging.info("Shutdown: " + COMMAND_SHUTDOWN_NOW)
            subprocess.run(COMMAND_SHUTDOWN_NOW, shell=True)
            step = 30
        else:
            # shorter press than 5s, restart or cancel restart
            show = subprocess.run(COMMAND_SHUTDOWN_SHOW, shell=True, capture_output=True)
            if show.stderr.decode().find(SHUTDOWN_FIND) > -1: # not currently shutting down
                logging.info("Scheduling restart: " + COMMAND_SHUTDOWN_RESTART)
                subprocess.run(COMMAND_SHUTDOWN_RESTART, shell=True)
                step = 20
            else:
                logging.info("Canceling restart: " + COMMAND_SHUTDOWN_CANCEL)
                subprocess.run(COMMAND_SHUTDOWN_CANCEL, shell=True)
                step = 5

    return

def main():
    global step
    
    logging.basicConfig(level=logging.INFO)

    GPIO.setmode(GPIO.BCM)

    GPIO.setup(CHANNEL_PULSE, GPIO.OUT)
    pwm = GPIO.PWM(CHANNEL_PULSE, 1000)
    brightness = 0
    pwm.start(brightness)

    GPIO.setup(CHANNEL_RESET, GPIO.IN, pull_up_down = GPIO.PUD_UP)

    GPIO.add_event_detect(CHANNEL_RESET, GPIO.BOTH,  callback = ShutdownButton, bouncetime = 200)
    logging.info("Added event handler.")

    while True:
        brightness = (brightness + step)
        if brightness <= 0 or brightness > 100:
            brightness = max(0, min(100, brightness))
            step = -step
        pwm.ChangeDutyCycle(brightness)
        time.sleep(.1)

if __name__ == '__main__':
    main()
