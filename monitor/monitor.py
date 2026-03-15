"""
Resource Monitor
VCC Assignment 3 - Allabaksh S (M25AI2123)

Monitors CPU, Memory, and Disk usage every 10 seconds.
Triggers auto-scaling when thresholds are exceeded.
"""

import psutil
import time
import subprocess
import sys
import os

POLL_INTERVAL = 10      # seconds between checks
SCALE_UP_THRESH = 75.0  # trigger scale-up above this %
SCALE_DOWN_THRESH = 40.0  # trigger scale-down below this %

scaled_up = False


def get_resource_usage():
    """Fetch current CPU, memory, and disk usage percentages."""
    cpu_pct = psutil.cpu_percent(interval=1)
    mem_pct = psutil.virtual_memory().percent
    disk_pct = psutil.disk_usage("/").percent
    return cpu_pct, mem_pct, disk_pct


def trigger_scale_up():
    """Invoke auto_scale.py to deploy a new cloud instance."""
    global scaled_up
    print(">> ALERT: Resource threshold exceeded! Initiating scale-up...")
    try:
        scale_script = os.path.join(
            os.path.dirname(__file__), "..", "scaling", "auto_scale.py"
        )
        subprocess.Popen([sys.executable, scale_script, "up"])
        scaled_up = True
        print(">> Scale-up process launched.")
    except Exception as e:
        print(f">> ERROR: Failed to trigger scale-up: {e}")


def trigger_scale_down():
    """Invoke auto_scale.py to terminate the cloud instance."""
    global scaled_up
    print(">> INFO: All metrics below threshold. Initiating scale-down...")
    try:
        scale_script = os.path.join(
            os.path.dirname(__file__), "..", "scaling", "auto_scale.py"
        )
        subprocess.Popen([sys.executable, scale_script, "down"])
        scaled_up = False
        print(">> Scale-down process launched.")
    except Exception as e:
        print(f">> ERROR: Failed to trigger scale-down: {e}")


def run_monitor():
    """Main monitoring loop — polls resources and manages scaling."""
    print(">> Fibonacci API Resource Monitor started.")
    print(f">> Scale-up threshold: {SCALE_UP_THRESH}%  |  Scale-down threshold: {SCALE_DOWN_THRESH}%")
    print(f">> Polling every {POLL_INTERVAL} seconds.\n")

    global scaled_up

    while True:
        cpu_pct, mem_pct, disk_pct = get_resource_usage()

        print(
            f">> CPU Usage: {cpu_pct}%, "
            f"Memory: {mem_pct}%, "
            f"Disk: {disk_pct}%"
        )

        # Check if any metric exceeds the scale-up threshold
        if not scaled_up and (
            cpu_pct > SCALE_UP_THRESH
            or mem_pct > SCALE_UP_THRESH
            or disk_pct > SCALE_UP_THRESH
        ):
            trigger_scale_up()

        # Check if all metrics drop below the scale-down threshold
        if scaled_up and (
            cpu_pct < SCALE_DOWN_THRESH
            and mem_pct < SCALE_DOWN_THRESH
            and disk_pct < SCALE_DOWN_THRESH
        ):
            trigger_scale_down()

        time.sleep(POLL_INTERVAL)


if __name__ == "__main__":
    run_monitor()
