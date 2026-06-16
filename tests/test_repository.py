import os
import unittest
import tempfile
from datetime import datetime
from alarm_clock.models.alarm import Alarm
from alarm_clock.services.storage import JsonAlarmRepository

class TestJsonAlarmRepository(unittest.TestCase):
    def setUp(self) -> None:
        # Create a temp file path for testing
        self.temp_db = tempfile.NamedTemporaryFile(suffix=".json", delete=False)
        self.temp_db.close()
        self.db_path = self.temp_db.name
        self.repository = JsonAlarmRepository(self.db_path)

    def tearDown(self) -> None:
        # Cleanup temp file
        if os.path.exists(self.db_path):
            try:
                os.remove(self.db_path)
            except OSError:
                pass

    def test_repo_initialization(self) -> None:
        # Should initialize the file with empty list
        self.assertTrue(os.path.exists(self.db_path))
        alarms = self.repository.get_all()
        self.assertEqual(alarms, [])

    def test_add_and_retrieve_alarm(self) -> None:
        scheduled_time = datetime(2026, 6, 17, 8, 30)
        alarm = Alarm(id=0, scheduled_time=scheduled_time, enabled=True, triggered=False)
        
        # Adding should auto-generate ID = 1
        added = self.repository.add(alarm)
        self.assertEqual(added.id, 1)
        
        # Verify it exists in db
        retrieved = self.repository.get_by_id(1)
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.id, 1)
        self.assertEqual(retrieved.scheduled_time, scheduled_time)
        self.assertTrue(retrieved.enabled)
        self.assertFalse(retrieved.triggered)
        
        # Verify list retrieval
        all_alarms = self.repository.get_all()
        self.assertEqual(len(all_alarms), 1)
        self.assertEqual(all_alarms[0].id, 1)

    def test_add_multiple_alarms_auto_increment(self) -> None:
        alarm1 = Alarm(id=0, scheduled_time=datetime(2026, 6, 17, 8, 30))
        alarm2 = Alarm(id=0, scheduled_time=datetime(2026, 6, 18, 9, 30))
        
        added1 = self.repository.add(alarm1)
        added2 = self.repository.add(alarm2)
        
        self.assertEqual(added1.id, 1)
        self.assertEqual(added2.id, 2)

    def test_add_explicit_id_and_collision(self) -> None:
        alarm1 = Alarm(id=10, scheduled_time=datetime(2026, 6, 17, 8, 30))
        added1 = self.repository.add(alarm1)
        self.assertEqual(added1.id, 10)
        
        # Collision
        alarm2 = Alarm(id=10, scheduled_time=datetime(2026, 6, 18, 9, 30))
        with self.assertRaises(ValueError):
            self.repository.add(alarm2)

    def test_update_alarm(self) -> None:
        alarm = Alarm(id=0, scheduled_time=datetime(2026, 6, 17, 8, 30), enabled=True, triggered=False)
        self.repository.add(alarm)
        
        # Modify and update
        retrieved = self.repository.get_by_id(1)
        retrieved.enabled = False
        retrieved.triggered = True
        
        self.repository.update(retrieved)
        
        # Re-fetch and verify
        updated = self.repository.get_by_id(1)
        self.assertFalse(updated.enabled)
        self.assertTrue(updated.triggered)

    def test_update_non_existent_alarm(self) -> None:
        alarm = Alarm(id=99, scheduled_time=datetime(2026, 6, 17, 8, 30))
        with self.assertRaises(ValueError):
            self.repository.update(alarm)

    def test_delete_alarm(self) -> None:
        alarm = Alarm(id=0, scheduled_time=datetime(2026, 6, 17, 8, 30))
        self.repository.add(alarm)
        
        # Verify deletion
        success = self.repository.delete(1)
        self.assertTrue(success)
        self.assertNil = self.repository.get_by_id(1)
        self.assertIsNone(self.repository.get_by_id(1))
        
        # Delete non-existent
        success_again = self.repository.delete(1)
        self.assertFalse(success_again)

if __name__ == "__main__":
    unittest.main()
