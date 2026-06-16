from datetime import datetime
from typing import Dict, Any

class Alarm:
    """
    Represents an Alarm domain entity with validation and serialization capabilities.
    """
    def __init__(self, id: int, scheduled_time: datetime, enabled: bool = True, triggered: bool = False):
        if not isinstance(id, int):
            raise TypeError("Alarm ID must be an integer.")
        if not isinstance(scheduled_time, datetime):
            raise TypeError("Alarm scheduled_time must be a datetime object.")
            
        self.id: int = id
        self.scheduled_time: datetime = scheduled_time
        self.enabled: bool = enabled
        self.triggered: bool = triggered

    def to_dict(self) -> Dict[str, Any]:
        """
        Serializes the Alarm object to a JSON-compatible dictionary.
        """
        return {
            "id": self.id,
            "scheduled_time": self.scheduled_time.isoformat(),
            "enabled": self.enabled,
            "triggered": self.triggered
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Alarm':
        """
        Deserializes a dictionary into an Alarm object.
        """
        required_fields = {"id", "scheduled_time", "enabled", "triggered"}
        missing = required_fields - data.keys()
        if missing:
            raise ValueError(f"Missing required fields for Alarm deserialization: {missing}")
            
        try:
            scheduled_time = datetime.fromisoformat(data["scheduled_time"])
        except (ValueError, TypeError) as e:
            raise ValueError(f"Invalid scheduled_time format (expected ISO 8601): {e}")

        return cls(
            id=int(data["id"]),
            scheduled_time=scheduled_time,
            enabled=bool(data["enabled"]),
            triggered=bool(data["triggered"])
        )

    def __repr__(self) -> str:
        return (f"Alarm(id={self.id}, "
                f"scheduled_time={self.scheduled_time.isoformat()}, "
                f"enabled={self.enabled}, "
                f"triggered={self.triggered})")
