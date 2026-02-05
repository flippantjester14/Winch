import pigpio
import time

'''
The servo moves to an open position when the switch is not pressed,
and to a locked position when the switch is pressed.
Run the script to observe the servo respond to the switch state
'''

servo_pin = 18
switch_pin = 27
io = None

def init():
    global io
    io = pigpio.pi()
    if not io.connected:
        raise RuntimeError("Failed to connect to pigpio daemon.")

    # servo init
    io.set_mode(servo_pin, pigpio.OUTPUT)

    # switch init
    io.set_mode(switch_pin, pigpio.INPUT)
    io.set_pull_up_down(switch_pin, pigpio.PUD_UP)

def lock_switch():
    io.hardware_PWM(servo_pin, 50, 90000)

def open_switch():
    io.hardware_PWM(servo_pin, 50, 50000)

def main():
    try:
        init()
        while True:
            if io.read(switch_pin):
                open_switch()
            else:
                lock_switch()
            time.sleep(0.1)
    except KeyboardInterrupt:
        print("Exiting...")
    finally:
        io.stop()

if __name__ == "__main__":
    main()