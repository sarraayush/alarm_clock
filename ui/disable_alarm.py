from alarm_clock.services.storage import AlarmRepository

class DisableAlarmHandler:
    """
    Toggles the state of an alarm to disabled, ignoring it during scheduler checks.
    """
    def __init__(self, repository: AlarmRepository):
        self.repository: AlarmRepository = repository

    def execute(self) -> None:
        print("Enter Alarm ID to disable:")
        input_id = input().strip()
        
        try:
            alarm_id = int(input_id)
        except ValueError:
            print("\n[Invalid Input] Alarm ID must be an integer.")
            return

        try:
            alarm = self.repository.get_by_id(alarm_id)
            if alarm is None:
                print(f"\n[Error] Alarm with ID {alarm_id} not found.")
                return
                
            alarm.enabled = False
            self.repository.update(alarm)
            print("\nAlarm disabled successfully.")
        except Exception as e:
            print(f"\n[Error] Failed to disable alarm: {e}")
