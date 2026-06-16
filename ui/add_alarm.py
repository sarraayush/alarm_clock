from typing import Callable, Any, Optional
from alarm_clock.services.storage import AlarmRepository
from alarm_clock.models.alarm import Alarm
from alarm_clock.utils.validators import AlarmDateTimeValidator, ValidationError

class AddAlarmHandler:
    """
    Step-by-step wizard to prompt the user for alarm configuration,
    validate inputs, and save the newly created alarm.
    """
    def __init__(self, repository: AlarmRepository):
        self.repository: AlarmRepository = repository

    def _prompt_field(self, prompt_text: str, validator_fn: Callable[[str], Any]) -> Optional[Any]:
        """
        Prompts the user repeatedly until a valid input is given or they cancel.
        """
        while True:
            print(prompt_text, end="")
            user_input = input().strip()
            
            if user_input.lower() in ("cancel", "exit"):
                return None
                
            try:
                return validator_fn(user_input)
            except ValidationError as e:
                print(f"[Invalid Input] {e} (Type 'cancel' to abort)")

    def execute(self) -> None:
        print("\n--- Add New Alarm (Type 'cancel' to abort) ---")
        
        day = self._prompt_field("Enter Day:\n", AlarmDateTimeValidator.validate_day)
        if day is None:
            print("Alarm addition cancelled.")
            return

        month = self._prompt_field("Enter Month:\n", AlarmDateTimeValidator.validate_month)
        if month is None:
            print("Alarm addition cancelled.")
            return

        year = self._prompt_field("Enter Year:\n", AlarmDateTimeValidator.validate_year)
        if year is None:
            print("Alarm addition cancelled.")
            return

        hour = self._prompt_field("Enter Hour:\n", AlarmDateTimeValidator.validate_hour)
        if hour is None:
            print("Alarm addition cancelled.")
            return

        minute = self._prompt_field("Enter Minute:\n", AlarmDateTimeValidator.validate_minute)
        if minute is None:
            print("Alarm addition cancelled.")
            return

        meridian = self._prompt_field("Enter Meridian (AM/PM):\n", AlarmDateTimeValidator.validate_meridian)
        if meridian is None:
            print("Alarm addition cancelled.")
            return

        try:
            # Construct the final future datetime
            scheduled_time = AlarmDateTimeValidator.construct_datetime(
                day=day,
                month=month,
                year=year,
                hour=hour,
                minute=minute,
                meridian=meridian
            )
            
            # Create the alarm entity (ID set to 0 for repository auto-increment)
            new_alarm = Alarm(id=0, scheduled_time=scheduled_time, enabled=True, triggered=False)
            self.repository.add(new_alarm)
            print("\nAlarm added successfully.")
            
        except ValidationError as e:
            print(f"\n[Validation Error] {e}")
        except Exception as e:
            print(f"\n[Error] Failed to add alarm to database: {e}")
