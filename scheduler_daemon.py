import os
import sys
import time
import logging
from alarm_clock.services.storage import JsonAlarmRepository
from alarm_clock.services.sound_player import Mp3SoundPlayer
from alarm_clock.services.scheduler import SchedulerService

# Setup Paths relative to this file
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
LOG_FILE = os.path.join(BASE_DIR, "scheduler.log")
PID_FILE = os.path.join(BASE_DIR, "scheduler.pid")
DB_FILE = os.path.join(BASE_DIR, "alarms.json")

# Configure Logging to log to both file and stdout (if run interactively)
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)s [%(name)s:%(lineno)d] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("alarm_clock.daemon")

# Define non-blocking process locking helpers
if os.name == 'nt':
    import msvcrt
    def acquire_lock(f) -> bool:
        try:
            f.seek(100)
            # LK_NBLCK tries to lock 1 byte in non-blocking mode.
            # Throws OSError/IOError if lock is already held.
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            return True
        except (OSError, IOError):
            return False
else:
    try:
        import fcntl
        def acquire_lock(f) -> bool:
            try:
                fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                return True
            except (OSError, IOError):
                return False
    except ImportError:
        def acquire_lock(f) -> bool:
            return True

def main() -> None:
    logger.info("Initializing Scheduler Daemon...")
    
    # Try to open or create the PID file
    try:
        pid_file = open(PID_FILE, "r+" if os.path.exists(PID_FILE) else "w+")
    except OSError as e:
        logger.error(f"Failed to open PID file: {e}")
        sys.exit(1)
        
    # Attempt to acquire exclusive lock
    if not acquire_lock(pid_file):
        logger.warning("Another instance of Scheduler Daemon is already running. Exiting.")
        pid_file.close()
        sys.exit(0)
        
    try:
        # Write own process ID to PID file
        pid_file.seek(0)
        pid_file.truncate(0)
        pid_file.write(str(os.getpid()))
        pid_file.flush()
        
        logger.info(f"Acquired lock on PID file. Running under PID: {os.getpid()}")
        
        # Instantiate services
        repository = JsonAlarmRepository(DB_FILE)
        sound_player = Mp3SoundPlayer()
        scheduler = SchedulerService(repository, sound_player)
        
        # Start execution
        scheduler.start()
        
    except KeyboardInterrupt:
        logger.info("Daemon termination signal received (Ctrl+C). Exiting.")
    except Exception as e:
        logger.critical(f"Daemon crashed due to unhandled exception: {e}", exc_info=True)
    finally:
        # Cleanup
        try:
            pid_file.close()
        except OSError:
            pass
        
        # Try to delete the pid file cleanly
        try:
            if os.path.exists(PID_FILE):
                os.remove(PID_FILE)
        except OSError:
            pass
        logger.info("Scheduler Daemon stopped.")

if __name__ == "__main__":
    main()
