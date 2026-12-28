"""Arm check: ask the real myCobot 280 M5 how it is doing. It never moves the arm.

What this program does
    It connects to the arm over the USB cable, asks a list of questions (software versions, power, joint angles, motor
    temperatures and voltages, errors) and prints the answers.

Why
    It is the safe first thing to run: it shows whether the cable, the port and the arm work before anything moves.

How to run it (PowerShell, from the project's main folder). COM5 is the USB port; Windows may give it another number.
    C:\\dev\\mycobot-venv\\Scripts\\python.exe -I hardware\\mycobot\\read_arm_state.py COM5

Words used below
    Servo   The motor in a joint, with its own sensor and electronics.
    Baud    The speed of the USB connection. The arm and this program must use the same one.
"""
import sys
import time

from pymycobot import MyCobot280, __version__

# Use the port typed after the command, or COM5 if none was given.
port = sys.argv[1] if len(sys.argv) > 1 else "COM5"
print(f"pymycobot {__version__}, port {port}, baud 115200")
mc = MyCobot280(port, 115200)
time.sleep(0.5)         # give the connection a moment to settle

# The questions. Every name starts with get_ or is_, which only read; nothing here can move the arm.
queries = [
    "get_system_version",
    "get_basic_version",
    "get_transponder_mode",
    "is_power_on",
    "is_all_servo_enable",
    "get_angles",
    "get_servo_temps",
    "get_servo_voltages",
    "get_error_information",
]
for name in queries:
    try:
        value = getattr(mc, name)()
    except Exception as exc:  # report and keep going: one unsupported query should not hide the rest
        value = f"ERROR {type(exc).__name__}: {exc}"
    print(f"{name}: {value}")
    time.sleep(0.2)

mc._serial_port.close()
