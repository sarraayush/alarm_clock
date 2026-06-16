from alarm_clock.services.storage import AlarmRepository

class ListAlarmHandler:
    """
    Renders all stored alarms in a formatted ASCII table.
    """
    def __init__(self, repository: AlarmRepository):
        self.repository: AlarmRepository = repository

    def execute(self) -> None:
        try:
            alarms = self.repository.get_all()
        except Exception as e:
            print(f"\n[Error] Failed to load alarms: {e}")
            return

        if not alarms:
            print("\nNo alarms found.")
            return

        print("\n----------------------------------------------------")
        print(f"{'ID':<6}{'Date':<14}{'Time':<12}{'Status'}")
        print("----------------------------------------------------")
        for alarm in alarms:
            # Format date as DD/MM/YYYY
            date_str = alarm.scheduled_time.strftime("%d/%m/%Y")
            # Format time as HH:MM AM/PM
            time_str = alarm.scheduled_time.strftime("%I:%M %p")
            
            # Formulate the status label
            if alarm.triggered:
                status = "Triggered"
            elif alarm.enabled:
                status = "Enabled"
            else:
                status = "Disabled"
                
            print(f"{alarm.id:<6}{date_str:<14}{time_str:<12}{status}")
        print("----------------------------------------------------")
