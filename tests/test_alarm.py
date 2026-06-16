import unittest
from datetime import datetime
from alarm_clock.models.alarm import Alarm

class TestAlarmModel(unittest.TestCase):
    def test_alarm_creation_success(self) -> None:
        scheduled_time = datetime(2026, 6, 17, 8, 30)
        alarm = Alarm(id=1, scheduled_time=scheduled_time, enabled=True, triggered=False)
        
        self.assertEqual(alarm.id, 1)
        self.assertEqual(alarm.scheduled_time, scheduled_time)
        self.assertTrue(alarm.enabled)
        self.assertFalse(alarm.triggered)

    def test_alarm_creation_type_validation(self) -> None:
        scheduled_time = datetime(2026, 6, 17, 8, 30)
        # Invalid ID type
        with self.assertRaises(TypeError):
            Alarm(id="not-an-int", scheduled_time=scheduled_time)
            
        # Invalid scheduled_time type
        with self.assertRaises(TypeError):
            Alarm(id=1, scheduled_time="not-a-datetime")

    def test_alarm_serialization(self) -> None:
        scheduled_time = datetime(2026, 6, 17, 8, 30)
        alarm = Alarm(id=1, scheduled_time=scheduled_time, enabled=True, triggered=False)
        
        serialized = alarm.to_dict()
        expected = {
            "id": 1,
            "scheduled_time": "2026-06-17T08:30:00",
            "enabled": True,
            "triggered": False
        }
        self.assertEqual(serialized, expected)

    def test_alarm_deserialization_success(self) -> None:
        data = {
            "id": 2,
            "scheduled_time": "2026-06-18T21:30:00",
            "enabled": False,
            "triggered": True
        }
        
        alarm = Alarm.from_dict(data)
        self.assertEqual(alarm.id, 2)
        self.assertEqual(alarm.scheduled_time, datetime(2026, 6, 18, 21, 30))
        self.assertFalse(alarm.enabled)
        self.assertTrue(alarm.triggered)

    def test_alarm_deserialization_missing_fields(self) -> None:
        data = {
            "id": 2,
            "enabled": False
        }
        with self.assertRaises(ValueError):
            Alarm.from_dict(data)

    def test_alarm_deserialization_invalid_date_format(self) -> None:
        data = {
            "id": 2,
            "scheduled_time": "invalid-date-format",
            "enabled": True,
            "triggered": False
        }
        with self.assertRaises(ValueError):
            Alarm.from_dict(data)

if __name__ == "__main__":
    unittest.main()
