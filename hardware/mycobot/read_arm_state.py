"""Read-only state check of a myCobot 280 M5 over USB serial. Sends only get_/is_ queries; never moves the arm."""
import sys
import time

from pymycobot import MyCobot280, __version__

port = sys.argv[1] if len(sys.argv) > 1 else "COM5"
print(f"pymycobot {__version__}, port {port}, baud 115200")
mc = MyCobot280(port, 115200)
time.sleep(0.5)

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
