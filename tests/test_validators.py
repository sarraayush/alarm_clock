import unittest
from datetime import datetime
from alarm_clock.utils.validators import AlarmDateTimeValidator, ValidationError

class TestAlarmValidators(unittest.TestCase):
    def test_validate_day(self) -> None:
        self.assertEqual(AlarmDateTimeValidator.validate_day("1"), 1)
        self.assertEqual(AlarmDateTimeValidator.validate_day("17"), 17)
        self.assertEqual(AlarmDateTimeValidator.validate_day("31"), 31)
        
        with self.assertRaises(ValidationError):
            AlarmDateTimeValidator.validate_day("0")
        with self.assertRaises(ValidationError):
            AlarmDateTimeValidator.validate_day("32")
        with self.assertRaises(ValidationError):
            AlarmDateTimeValidator.validate_day("abc")

    def test_validate_month(self) -> None:
        self.assertEqual(AlarmDateTimeValidator.validate_month("1"), 1)
        self.assertEqual(AlarmDateTimeValidator.validate_month("6"), 6)
        self.assertEqual(AlarmDateTimeValidator.validate_month("12"), 12)
        
        with self.assertRaises(ValidationError):
            AlarmDateTimeValidator.validate_month("0")
        with self.assertRaises(ValidationError):
            AlarmDateTimeValidator.validate_month("13")
        with self.assertRaises(ValidationError):
            AlarmDateTimeValidator.validate_month("xyz")

    def test_validate_year(self) -> None:
        self.assertEqual(AlarmDateTimeValidator.validate_year("2026", current_year=2026), 2026)
        self.assertEqual(AlarmDateTimeValidator.validate_year("2030", current_year=2026), 2030)
        
        # Past year
        with self.assertRaises(ValidationError):
            AlarmDateTimeValidator.validate_year("2025", current_year=2026)
        # Non-numeric
        with self.assertRaises(ValidationError):
            AlarmDateTimeValidator.validate_year("abcd", current_year=2026)
        # More than 4 digits
        with self.assertRaises(ValidationError):
            AlarmDateTimeValidator.validate_year("10000", current_year=2026)

    def test_validate_hour(self) -> None:
        self.assertEqual(AlarmDateTimeValidator.validate_hour("1"), 1)
        self.assertEqual(AlarmDateTimeValidator.validate_hour("12"), 12)
        
        with self.assertRaises(ValidationError):
            AlarmDateTimeValidator.validate_hour("0")
        with self.assertRaises(ValidationError):
            AlarmDateTimeValidator.validate_hour("13")
        with self.assertRaises(ValidationError):
            AlarmDateTimeValidator.validate_hour("a")

    def test_validate_minute(self) -> None:
        self.assertEqual(AlarmDateTimeValidator.validate_minute("0"), 0)
        self.assertEqual(AlarmDateTimeValidator.validate_minute("30"), 30)
        self.assertEqual(AlarmDateTimeValidator.validate_minute("59"), 59)
        
        with self.assertRaises(ValidationError):
            AlarmDateTimeValidator.validate_minute("-1")
        with self.assertRaises(ValidationError):
            AlarmDateTimeValidator.validate_minute("60")

    def test_validate_meridian(self) -> None:
        self.assertEqual(AlarmDateTimeValidator.validate_meridian("AM"), "AM")
        self.assertEqual(AlarmDateTimeValidator.validate_meridian("pm"), "PM")
        self.assertEqual(AlarmDateTimeValidator.validate_meridian(" am "), "AM")
        
        with self.assertRaises(ValidationError):
            AlarmDateTimeValidator.validate_meridian("invalid")

    def test_construct_datetime_am_pm_conversions(self) -> None:
        ref_now = datetime(2026, 6, 16, 12, 0) # June 16, 2026, 12:00 PM
        
        # Test 12:30 AM (runs at 00:30 next day to be in future)
        dt = AlarmDateTimeValidator.construct_datetime(
            day=17, month=6, year=2026, hour=12, minute=30, meridian="AM", now=ref_now
        )
        self.assertEqual(dt, datetime(2026, 6, 17, 0, 30))
        
        # Test 8:30 AM
        dt = AlarmDateTimeValidator.construct_datetime(
            day=17, month=6, year=2026, hour=8, minute=30, meridian="AM", now=ref_now
        )
        self.assertEqual(dt, datetime(2026, 6, 17, 8, 30))

        # Test 12:30 PM (same day, 12:30, which is in future)
        dt = AlarmDateTimeValidator.construct_datetime(
            day=16, month=6, year=2026, hour=12, minute=30, meridian="PM", now=ref_now
        )
        self.assertEqual(dt, datetime(2026, 6, 16, 12, 30))

        # Test 9:45 PM
        dt = AlarmDateTimeValidator.construct_datetime(
            day=16, month=6, year=2026, hour=9, minute=45, meridian="PM", now=ref_now
        )
        self.assertEqual(dt, datetime(2026, 6, 16, 21, 45))

    def test_construct_datetime_in_past(self) -> None:
        ref_now = datetime(2026, 6, 16, 12, 0)
        
        # Alarm same day but 11:30 AM (which is past relative to 12:00 PM)
        with self.assertRaises(ValidationError):
            AlarmDateTimeValidator.construct_datetime(
                day=16, month=6, year=2026, hour=11, minute=30, meridian="AM", now=ref_now
            )

if __name__ == "__main__":
    unittest.main()
