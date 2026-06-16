import logging
import time
from datetime import datetime
from typing import Optional
from alarm_clock.services.storage import AlarmRepository
from alarm_clock.services.sound_player import SoundPlayer

logger = logging.getLogger("alarm_clock.scheduler")

class SchedulerService:
    """
    Coordinates alarm state evaluation and trigger actions.
    Designed for continuous long-running background execution.
    """
    def __init__(self, repository: AlarmRepository, sound_player: SoundPlayer):
        self.repository: AlarmRepository = repository
        self.sound_player: SoundPlayer = sound_player
        self._running: bool = False

    def start(self) -> None:
        """
        Runs the polling loop. Blocks until stop() is called or process exits.
        """
        self._running = True
        logger.info("Scheduler loop started.")
        
        while self._running:
            try:
                self.check_and_trigger_alarms()
            except Exception as e:
                # Catch all errors (e.g. JSON decode error, file access denied, temporary lock)
                # to prevent the background daemon from terminating.
                logger.error(f"Transient error in scheduler cycle: {e}", exc_info=True)
            
            time.sleep(1)

    def stop(self) -> None:
        """
        Signals the polling loop to stop.
        """
        self._running = False
        logger.info("Scheduler loop shutdown initiated.")

    def check_and_trigger_alarms(self, now: Optional[datetime] = None) -> None:
        """
        Compares all active alarms against the current time and fires them if due.
        """
        if now is None:
            now = datetime.now()
            
        alarms = self.repository.get_all()
        
        for alarm in alarms:
            if alarm.enabled and not alarm.triggered and now >= alarm.scheduled_time:
                logger.info(f"Alarm ID {alarm.id} is due! Scheduled: {alarm.scheduled_time.isoformat()}")
                try:
                    # Non-blocking sound playback
                    self.sound_player.play_alarm_sound()
                    
                    # Update status to triggered
                    alarm.triggered = True
                    self.repository.update(alarm)
                    logger.info(f"Alarm ID {alarm.id} marked as triggered in database.")
                except Exception as e:
                    logger.error(f"Error executing trigger actions for alarm {alarm.id}: {e}", exc_info=True)
