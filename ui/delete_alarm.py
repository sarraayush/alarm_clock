from alarm_clock.services.storage import AlarmRepository

class DeleteAlarmHandler:
    """
    Handles removing an alarm from storage by ID.
    """
    def __init__(self, repository: AlarmRepository):
        self.repository: AlarmRepository = repository

    def execute(self) -> None:
        print("Enter Alarm ID to delete:")
        input_id = input().strip()
        
        try:
            alarm_id = int(input_id)
        except ValueError:
            print("\n[Invalid Input] Alarm ID must be an integer.")
            return

        try:
            success = self.repository.delete(alarm_id)
            if success:
                print("\nAlarm deleted successfully.")
            else:
                print(f"\n[Error] Alarm with ID {alarm_id} not found.")
        except Exception as e:
            print(f"\n[Error] Failed to delete alarm: {e}")
