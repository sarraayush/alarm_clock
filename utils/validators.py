from datetime import datetime
from typing import Optional

class ValidationError(Exception):
    """Custom exception raised for validation failures in input formatting or logic."""
    pass

class AlarmDateTimeValidator:
    @staticmethod
    def validate_day(day_str: str) -> int:
        try:
            day = int(day_str)
            if not (1 <= day <= 31):
                raise ValidationError("Day must be between 1 and 31.")
            return day
        except ValueError:
            raise ValidationError("Day must be a valid integer.")

    @staticmethod
    def validate_month(month_str: str) -> int:
        try:
            month = int(month_str)
            if not (1 <= month <= 12):
                raise ValidationError("Month must be between 1 and 12.")
            return month
        except ValueError:
            raise ValidationError("Month must be a valid integer.")

    @staticmethod
    def validate_year(year_str: str, current_year: int = datetime.now().year) -> int:
        try:
            year = int(year_str)
            if year < current_year:
                raise ValidationError(f"Year cannot be in the past (must be >= {current_year}).")
            if year > 9999:
                raise ValidationError("Year must be a 4-digit number (<= 9999).")
            return year
        except ValueError:
            raise ValidationError("Year must be a valid integer.")

    @staticmethod
    def validate_hour(hour_str: str) -> int:
        try:
            hour = int(hour_str)
            if not (1 <= hour <= 12):
                raise ValidationError("Hour must be between 1 and 12.")
            return hour
        except ValueError:
            raise ValidationError("Hour must be a valid integer.")

    @staticmethod
    def validate_minute(minute_str: str) -> int:
        try:
            minute = int(minute_str)
            if not (0 <= minute <= 59):
                raise ValidationError("Minute must be between 0 and 59.")
            return minute
        except ValueError:
            raise ValidationError("Minute must be a valid integer.")

    @staticmethod
    def validate_meridian(meridian_str: str) -> str:
        cleaned = meridian_str.strip().upper()
        if cleaned not in ("AM", "PM"):
            raise ValidationError("Meridian must be 'AM' or 'PM'.")
        return cleaned

    @classmethod
    def construct_datetime(
        cls, 
        day: int, 
        month: int, 
        year: int, 
        hour: int, 
        minute: int, 
        meridian: str,
        now: Optional[datetime] = None
    ) -> datetime:
        """
        Constructs and validates a datetime object.
        Converts 12-hour format with AM/PM to 24-hour format.
        """
        if now is None:
            now = datetime.now()

        # Convert hour based on AM/PM
        if meridian == "AM":
            if hour == 12:
                hour_24 = 0
            else:
                hour_24 = hour
        else:  # PM
            if hour == 12:
                hour_24 = 12
            else:
                hour_24 = hour + 12
        
        try:
            scheduled_time = datetime(year, month, day, hour_24, minute)
        except ValueError as e:
            raise ValidationError(f"Invalid date configuration: {e}")
            
        # Ensure it is in the future
        if scheduled_time <= now:
            raise ValidationError(
                f"Alarm scheduled time {scheduled_time.strftime('%d/%m/%Y %I:%M %p')} must be in the future (current: {now.strftime('%d/%m/%Y %I:%M %p')})."
            )
            
        return scheduled_time
