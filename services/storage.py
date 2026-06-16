import json
import os
import threading
from abc import ABC, abstractmethod
from contextlib import contextmanager
from typing import List, Optional, Generator
from alarm_clock.models.alarm import Alarm

# Setup cross-process file locking utilities based on platform
if os.name == 'nt':
    import msvcrt
    @contextmanager
    def file_lock(file_handle) -> Generator[None, None, None]:
        try:
            # Lock the first 10MB of the file. LK_LOCK blocks until lock is acquired.
            msvcrt.locking(file_handle.fileno(), msvcrt.LK_LOCK, 10000000)
            yield
        finally:
            try:
                # Seek to 0 first to ensure unlock happens on the proper descriptor range
                file_handle.seek(0)
                msvcrt.locking(file_handle.fileno(), msvcrt.LK_UNLCK, 10000000)
            except OSError:
                pass
else:
    try:
        import fcntl
        @contextmanager
        def file_lock(file_handle) -> Generator[None, None, None]:
            try:
                fcntl.flock(file_handle.fileno(), fcntl.LOCK_EX)
                yield
            finally:
                fcntl.flock(file_handle.fileno(), fcntl.LOCK_UN)
    except ImportError:
        @contextmanager
        def file_lock(file_handle) -> Generator[None, None, None]:
            yield

class AlarmRepository(ABC):
    """
    Abstract Base Class defining the contract for Alarm Persistence.
    """
    @abstractmethod
    def get_all(self) -> List[Alarm]:
        pass

    @abstractmethod
    def get_by_id(self, alarm_id: int) -> Optional[Alarm]:
        pass

    @abstractmethod
    def add(self, alarm: Alarm) -> Alarm:
        pass

    @abstractmethod
    def update(self, alarm: Alarm) -> None:
        pass

    @abstractmethod
    def delete(self, alarm_id: int) -> bool:
        pass


class JsonAlarmRepository(AlarmRepository):
    """
    Concrete implementation of AlarmRepository that stores data in a JSON file.
    Utilizes process-level file locks and thread-level mutexes to guarantee thread-safety and process-safety.
    """
    def __init__(self, file_path: str):
        self.file_path = os.path.abspath(file_path)
        self._thread_lock = threading.Lock()
        
        # Ensure directories and database file exist
        dir_name = os.path.dirname(self.file_path)
        if dir_name and not os.path.exists(dir_name):
            os.makedirs(dir_name, exist_ok=True)
            
        if not os.path.exists(self.file_path) or os.path.getsize(self.file_path) == 0:
            self._write_empty()

    def _write_empty(self) -> None:
        with self._thread_lock:
            with open(self.file_path, "w") as f:
                json.dump([], f)

    @contextmanager
    def _open_locked(self) -> Generator[open, None, None]:
        """
        Context manager to acquire both thread and file lock.
        Opens in r+ mode to avoid immediate truncation before lock acquisition.
        """
        with self._thread_lock:
            with open(self.file_path, "r+") as f:
                with file_lock(f):
                    yield f

    def _read_all_raw(self, f) -> List[Alarm]:
        f.seek(0)
        content = f.read()
        if not content.strip():
            return []
        try:
            data = json.loads(content)
            if not isinstance(data, list):
                raise ValueError("JSON root is not a list")
            return [Alarm.from_dict(d) for d in data]
        except (json.JSONDecodeError, ValueError) as e:
            raise RuntimeError(f"Database file at '{self.file_path}' is corrupted: {e}")

    def _write_all_raw(self, f, alarms: List[Alarm]) -> None:
        data_list = [alarm.to_dict() for alarm in alarms]
        f.seek(0)
        f.truncate(0)
        json.dump(data_list, f, indent=2)
        f.flush()
        try:
            os.fsync(f.fileno())
        except OSError:
            pass

    def get_all(self) -> List[Alarm]:
        """
        Retrieves all alarms from the JSON database.
        """
        with self._open_locked() as f:
            return self._read_all_raw(f)

    def get_by_id(self, alarm_id: int) -> Optional[Alarm]:
        """
        Retrieves an alarm by its unique identifier.
        """
        with self._open_locked() as f:
            alarms = self._read_all_raw(f)
            for alarm in alarms:
                if alarm.id == alarm_id:
                    return alarm
        return None

    def add(self, alarm: Alarm) -> Alarm:
        """
        Adds a new alarm to the JSON database. Auto-generates the ID if not specified or 0.
        """
        with self._open_locked() as f:
            alarms = self._read_all_raw(f)
            
            # Auto-increment ID generation
            if alarm.id <= 0:
                max_id = max((a.id for a in alarms), default=0)
                alarm.id = max_id + 1
            else:
                # Check for ID collisions
                if any(a.id == alarm.id for a in alarms):
                    raise ValueError(f"Alarm with ID {alarm.id} already exists.")
                    
            alarms.append(alarm)
            self._write_all_raw(f, alarms)
            return alarm

    def update(self, alarm: Alarm) -> None:
        """
        Updates an existing alarm. Raises ValueError if the alarm doesn't exist.
        """
        with self._open_locked() as f:
            alarms = self._read_all_raw(f)
            found = False
            for i, a in enumerate(alarms):
                if a.id == alarm.id:
                    alarms[i] = alarm
                    found = True
                    break
            if not found:
                raise ValueError(f"Alarm with ID {alarm.id} not found in database.")
            self._write_all_raw(f, alarms)

    def delete(self, alarm_id: int) -> bool:
        """
        Permanently deletes an alarm by ID. Returns True if deleted, False otherwise.
        """
        with self._open_locked() as f:
            alarms = self._read_all_raw(f)
            original_len = len(alarms)
            alarms = [a for a in alarms if a.id != alarm_id]
            
            if len(alarms) == original_len:
                return False
                
            self._write_all_raw(f, alarms)
            return True
