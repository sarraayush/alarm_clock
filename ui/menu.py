import os
from typing import Optional
from alarm_clock.services.storage import AlarmRepository
from alarm_clock.ui.list_alarm import ListAlarmHandler
from alarm_clock.ui.add_alarm import AddAlarmHandler
from alarm_clock.ui.delete_alarm import DeleteAlarmHandler
from alarm_clock.ui.enable_alarm import EnableAlarmHandler
from alarm_clock.ui.disable_alarm import DisableAlarmHandler

class MenuController:
    """
    Main controller for the CLI menu loop. 
    Maintains status of the scheduler process and routes input to action handlers.
    """
    def __init__(self, repository: AlarmRepository, pid_file_path: str):
        self.repository: AlarmRepository = repository
        self.pid_file_path: str = pid_file_path
        
        # Instantiate sub-handlers
        self.list_handler = ListAlarmHandler(repository)
        self.add_handler = AddAlarmHandler(repository)
        self.delete_handler = DeleteAlarmHandler(repository)
        self.enable_handler = EnableAlarmHandler(repository)
        self.disable_handler = DisableAlarmHandler(repository)

    def _is_scheduler_running(self) -> tuple[bool, Optional[int]]:
        """
        Detects if the scheduler daemon process is running using its PID file.
        """
        if not os.path.exists(self.pid_file_path):
            return False, None
            
        try:
            with open(self.pid_file_path, "r") as f:
                content = f.read().strip()
                if not content:
                    return False, None
                pid = int(content)
        except Exception:
            return False, None

        if os.name == 'nt':
            import ctypes
            kernel32 = ctypes.windll.kernel32
            PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
            h_process = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
            if not h_process:
                return False, None
            exit_code = ctypes.c_ulong()
            kernel32.GetExitCodeProcess(h_process, ctypes.byref(exit_code))
            kernel32.CloseHandle(h_process)
            if exit_code.value == 259: # STILL_ACTIVE
                return True, pid
            return False, None
        else:
            import errno
            try:
                # Query process status without signaling it
                os.kill(pid, 0)
                return True, pid
            except OSError as e:
                # On Unix, ESRCH indicates the process is dead.
                if e.errno == errno.ESRCH:
                    return False, None
                # Permission error (EPERM) or other OS error means it exists
                return True, pid

    def run(self) -> None:
        """
        Runs the interactive CLI loop.
        """
        while True:
            # Check scheduler status
            running, pid = self._is_scheduler_running()
            status_str = f"Running (PID: {pid})" if running else "STOPPED"
            
            print("\n========================")
            print(" Alarm Clock Application")
            print("========================")
            print(f"Scheduler Status: {status_str}")
            print("------------------------")
            print("1. List Alarms")
            print("2. Add Alarm")
            print("3. Delete Alarm")
            print("4. Disable Alarm")
            print("5. Enable Alarm")
            print("6. Exit")
            print("\nChoose an option: ", end="")
            
            choice = input().strip()
            
            if choice == "1":
                self.list_handler.execute()
            elif choice == "2":
                self.add_handler.execute()
            elif choice == "3":
                self.delete_handler.execute()
            elif choice == "4":
                self.disable_handler.execute()
            elif choice == "5":
                self.enable_handler.execute()
            elif choice == "6":
                print("\nExiting. Alarms will continue to trigger in the background.")
                break
            else:
                print("\n[Invalid Selection] Please choose a number between 1 and 6.")
