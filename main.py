import os
import sys

# Bootstrap sys.path to resolve imports correctly from any directory
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
PARENT_DIR = os.path.dirname(BASE_DIR)
if PARENT_DIR not in sys.path:
    sys.path.insert(0, PARENT_DIR)

import time
import signal
import argparse
import subprocess
from typing import Optional
from alarm_clock.services.storage import JsonAlarmRepository
from alarm_clock.ui.menu import MenuController

PID_FILE = os.path.join(BASE_DIR, "scheduler.pid")
DB_FILE = os.path.join(BASE_DIR, "alarms.json")

def get_running_scheduler_pid() -> Optional[int]:
    """
    Checks if the scheduler process is running and returns its PID.
    """
    if not os.path.exists(PID_FILE):
        return None
        
    try:
        with open(PID_FILE, "r") as f:
            content = f.read().strip()
            if not content:
                return None
            pid = int(content)
    except Exception:
        return None

    if os.name == 'nt':
        import ctypes
        kernel32 = ctypes.windll.kernel32
        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        h_process = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
        if not h_process:
            return None
        exit_code = ctypes.c_ulong()
        kernel32.GetExitCodeProcess(h_process, ctypes.byref(exit_code))
        kernel32.CloseHandle(h_process)
        if exit_code.value == 259: # STILL_ACTIVE
            return pid
        return None
    else:
        import errno
        try:
            # Check process status using signal 0
            os.kill(pid, 0)
            return pid
        except OSError as e:
            # On Unix, ESRCH indicates the process does not exist.
            if e.errno == errno.ESRCH:
                return None
            # Permission error (EPERM) or other OS error means it exists
            return pid

def spawn_scheduler_daemon() -> None:
    """
    Spawns the scheduler script as a detached background process.
    """
    # Use sys.executable to run with the same Python environment
    cmd = [sys.executable, "-m", "alarm_clock.scheduler_daemon"]
    
    # Detach process depending on OS platform
    if os.name == 'nt':
        # Windows creation flags to detach the process completely from the current CLI console
        DETACHED_PROCESS = 0x00000008
        CREATE_NEW_PROCESS_GROUP = 0x00000200
        CREATE_BREAKAWAY_FROM_JOB = 0x01000000
        
        try:
            subprocess.Popen(
                cmd,
                creationflags=DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP | CREATE_BREAKAWAY_FROM_JOB,
                close_fds=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                cwd=PARENT_DIR
            )
        except OSError:
            # Fallback if breakaway from job is not allowed by system policy/environment
            subprocess.Popen(
                cmd,
                creationflags=DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP,
                close_fds=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                cwd=PARENT_DIR
            )
    else:
        # Unix-like background execution using session detaching
        subprocess.Popen(
            cmd,
            start_new_session=True,
            close_fds=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            cwd=PARENT_DIR
        )

def handle_stop() -> None:
    """
    Stops the background scheduler daemon if it is running.
    """
    pid = get_running_scheduler_pid()
    if pid is None:
        print("No active scheduler daemon found running.")
        return

    print(f"Stopping scheduler daemon (PID: {pid})...")
    try:
        # Send termination signal
        os.kill(pid, signal.SIGTERM)
        
        # Polling for process shutdown
        for _ in range(10):
            time.sleep(0.2)
            if get_running_scheduler_pid() is None:
                print("Scheduler daemon stopped successfully.")
                break
        else:
            print("Daemon failed to stop in a timely manner. Force-killing...")
            try:
                # Force kill
                if os.name == 'nt':
                    # Windows taskkill fallback
                    subprocess.run(["taskkill", "/F", "/PID", str(pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                else:
                    os.kill(pid, signal.SIGKILL)
                print("Daemon force-killed.")
            except OSError:
                pass
                
        # Clean up lockfile if it still remains
        if os.path.exists(PID_FILE):
            try:
                os.remove(PID_FILE)
            except OSError:
                pass
                
    except OSError as e:
        print(f"Failed to terminate process {pid}: {e}")

def handle_start() -> None:
    """
    Starts the scheduler daemon if it is not already running.
    """
    pid = get_running_scheduler_pid()
    if pid is not None:
        print(f"Scheduler daemon is already running (PID: {pid}).")
        return
        
    print("Starting background scheduler daemon...")
    spawn_scheduler_daemon()
    
    # Wait to verify start
    for _ in range(10):
        time.sleep(0.2)
        pid = get_running_scheduler_pid()
        if pid is not None:
            print(f"Scheduler daemon started successfully (PID: {pid}).")
            return
            
    print("[Error] Failed to verify scheduler daemon startup. Check alarm_clock/scheduler.log for details.")

def handle_status() -> None:
    """
    Prints the running status of the scheduler daemon.
    """
    pid = get_running_scheduler_pid()
    if pid is not None:
        print(f"Scheduler Daemon: RUNNING (PID: {pid})")
    else:
        print("Scheduler Daemon: STOPPED")

def main() -> None:
    parser = argparse.ArgumentParser(description="Alarm Clock CLI Application")
    parser.add_argument("--start", action="store_true", help="Start the background scheduler daemon.")
    parser.add_argument("--stop", action="store_true", help="Stop the background scheduler daemon.")
    parser.add_argument("--status", action="store_true", help="Check the background scheduler status.")
    
    args = parser.parse_args()
    
    if args.stop:
        handle_stop()
        sys.exit(0)
    elif args.start:
        handle_start()
        sys.exit(0)
    elif args.status:
        handle_status()
        sys.exit(0)
        
    # Standard Flow: Launch CLI Menu
    # 1. Ensure scheduler daemon is running
    pid = get_running_scheduler_pid()
    if pid is None:
        spawn_scheduler_daemon()
        # Give a small delay for lock file generation
        time.sleep(0.5)
        
    # 2. Instantiate repository and menu loop
    try:
        repository = JsonAlarmRepository(DB_FILE)
        menu = MenuController(repository, PID_FILE)
        menu.run()
    except KeyboardInterrupt:
        print("\nExiting. Alarms will continue to trigger in the background.")
    except Exception as e:
        print(f"\n[Fatal Error] Application crashed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
