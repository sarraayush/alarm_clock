from alarm_clock.services.storage import AlarmRepository

class EnableAlarmHandler:
    """
    Enables a stored alarm. Resets the triggered flag so it can fire again.
    """
    def __init__(self, repository: AlarmRepository):
        self.repository: AlarmRepository = repository

    def execute(self) -> None:
        print("Enter Alarm ID to enable:")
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
                
            alarm.enabled = True
            alarm.triggered = False  # Reset triggered state so it can be re-evaluated
            
            self.repository.update(alarm)
            print("\nAlarm enabled successfully.")
        except Exception as e:
            print(f"\n[Error] Failed to enable alarm: {e}")
