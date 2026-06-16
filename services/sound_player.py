import os
import threading
import time
from abc import ABC, abstractmethod

class SoundPlayer(ABC):
    """
    Abstract Base Class defining the sound player interface.
    """
    @abstractmethod
    def play_alarm_sound(self) -> None:
        """
        Plays the alarm sound. This method must be non-blocking.
        """
        pass


class BeepSoundPlayer(SoundPlayer):
    """
    Concrete SoundPlayer implementation.
    Uses winsound.Beep on Windows, and falls back to terminal bell '\a' on other platforms.
    Plays in a background thread so as to not block the caller (Scheduler).
    """
    def play_alarm_sound(self) -> None:
        """
        Asynchronously plays the alarm sound.
        """
        thread = threading.Thread(target=self._play_loop, daemon=True)
        thread.start()

    def _play_loop(self) -> None:
        # Play 5 double-beeps to form a realistic alarm sound pattern
        frequency = 1200  # 1.2 kHz pitch
        duration = 300   # 300 ms duration
        
        if os.name == 'nt':
            import winsound
            for _ in range(5):
                try:
                    # Double beep
                    winsound.Beep(frequency, duration)
                    time.sleep(0.1)
                    winsound.Beep(frequency, duration)
                except Exception:
                    # Fallback to terminal bell if winsound fails
                    print("\a", end="", flush=True)
                time.sleep(0.8)  # Inter-alarm delay
        else:
            for _ in range(5):
                print("\a", end="", flush=True)
                time.sleep(0.4)
                print("\a", end="", flush=True)
                time.sleep(1.0)


class Mp3SoundPlayer(SoundPlayer):
    """
    Concrete SoundPlayer implementation that plays the audio file
    present in the models folder (audio.mp3) when an alarm triggers.
    """
    def play_alarm_sound(self) -> None:
        """
        Asynchronously plays the alarm sound in a background thread.
        """
        thread = threading.Thread(target=self._play_loop, daemon=True)
        thread.start()

    def _play_loop(self) -> None:
        import sys
        base_dir = os.path.dirname(os.path.abspath(__file__))
        audio_path = os.path.abspath(os.path.join(base_dir, "..", "models", "audio.mp3"))

        if not os.path.exists(audio_path):
            print(f"\n[Warning] Audio file not found at: {audio_path}. Falling back to beep.")
            self._fallback_beep()
            return

        if os.name == 'nt':
            import ctypes
            winmm = ctypes.windll.winmm
            # Ensure it is closed before opening again
            winmm.mciSendStringW('close alarm_mp3', None, 0, 0)
            
            # Open the audio file using alias
            cmd_open = f'open "{audio_path}" type mpegvideo alias alarm_mp3'
            res_open = winmm.mciSendStringW(cmd_open, None, 0, 0)
            if res_open != 0:
                print(f"\n[Warning] Failed to open audio via MCI (code {res_open}). Falling back to beep.")
                self._fallback_beep()
                return

            # Play the audio file
            res_play = winmm.mciSendStringW('play alarm_mp3', None, 0, 0)
            if res_play != 0:
                print(f"\n[Warning] Failed to play audio via MCI (code {res_play}). Falling back to beep.")
                winmm.mciSendStringW('close alarm_mp3', None, 0, 0)
                self._fallback_beep()
                return

            # Play for 20 seconds, then close the media handle
            time.sleep(20)
            winmm.mciSendStringW('close alarm_mp3', None, 0, 0)
        elif sys.platform == 'darwin':
            import subprocess
            try:
                subprocess.run(["afplay", audio_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except Exception:
                self._fallback_beep()
        else:
            import subprocess
            # Try standard Linux player utilities
            for player in ["mpg123", "mplayer", "paplay"]:
                try:
                    subprocess.run([player, audio_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    break
                except FileNotFoundError:
                    continue
            else:
                self._fallback_beep()

    def _fallback_beep(self) -> None:
        frequency = 1200
        duration = 300
        if os.name == 'nt':
            import winsound
            for _ in range(5):
                try:
                    winsound.Beep(frequency, duration)
                    time.sleep(0.1)
                    winsound.Beep(frequency, duration)
                except Exception:
                    print("\a", end="", flush=True)
                time.sleep(0.8)
        else:
            for _ in range(5):
                print("\a", end="", flush=True)
                time.sleep(0.4)
                print("\a", end="", flush=True)
                time.sleep(1.0)

