import subprocess
import cv2
import ctypes
import time
import threading
import os

my_device = '192.168.0.183'  # Change this to your device name or IP
connected = False


def check_connection():
    global connected
    check = subprocess.run(f'ping -n 1 -w 4000 {my_device}', stdout=subprocess.PIPE, shell=True)
    check_output = check.stdout.decode('utf-8')
    check_lines = check_output.splitlines()
    if len(check_lines) >= 3:
        state = check_lines[2].split()
        if state[-1] == 'unreachable.' or state[-1] == 'out.':
            connected = False
        else:
            connected = True
    else:
        connected = False
    return connected


def screen_locked():
    return ctypes.windll.user32.GetForegroundWindow() == 0


def warning():
    ctypes.windll.user32.MessageBoxTimeoutW(0, "Unauthorized access detected. Please contact administrator.", "Warning",
                                            0x30, 0, 5000)


def capture_photo():
    camera = cv2.VideoCapture(0)
    return_value, image = camera.read()
    if return_value:
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        folder_path = 'intruder_photos'

        # Check if the folder exists, and create it if it doesn't
        if not os.path.exists(folder_path):
            os.makedirs(folder_path)

        filename = f"{folder_path}/intruder_photo_{timestamp}.jpg"
        cv2.imwrite(filename, image)
    camera.release()


def monitor_screen_and_connection():
    while True:
        if not screen_locked() and not connected:
            warning()
            capture_photo()
        time.sleep(3)  # Adjust the interval as needed


# Making monitoring thread
monitor_thread = threading.Thread(target=monitor_screen_and_connection, daemon=True)
# Daemonize the thread so it stops when the main program exits
thread_has_run = False

# Main program loop (you may add other functionalities here if needed)
while True:
    device_state = check_connection()
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    print(f'\033[92m{timestamp} Device Connection State: {device_state}')
    if not device_state:
        ctypes.windll.user32.LockWorkStation()  # Locking the Screen
    if not thread_has_run:
        # Starting the thread once
        monitor_thread.start()
        thread_has_run = True
    time.sleep(1)
