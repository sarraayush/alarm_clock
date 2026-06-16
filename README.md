# ⏰ Alarm Clock CLI Application

A lightweight, robust, and asynchronous Command-Line Interface (CLI) Alarm Clock application built with Python. It features a detached background scheduler daemon that monitors and triggers alarms even when the management interface is closed.

---

## 🚀 How to Run the Project

Follow these step-by-step commands to get the application up and running.

### Step 1: Open Terminal & Navigate to the Project Folder
Ensure you are in the directory containing `main.py`:
```powershell
cd "D:\Agent proton\betterhq_assignment\alarm_clock"
```

### Step 2: Activate the Virtual Environment
Activate the pre-configured Python virtual environment (`.venv`) based on your operating system/shell:

* **Windows PowerShell** (recommended):
  ```powershell
  .\.venv\Scripts\Activate.ps1
  ```
  *(Note: If you receive a script execution policy restriction error, run: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process; .\.venv\Scripts\Activate.ps1`)*

* **Windows Command Prompt (cmd)**:
  ```cmd
  .\.venv\Scripts\activate.bat
  ```

* **Linux / macOS**:
  ```bash
  source .venv/bin/activate
  ```

When successfully activated, you will see `(alarm_clock)` prepended to your command prompt.

### Step 3: Run the Main Application
Start the interactive management menu:
```powershell
python main.py
```

---

## 🛠️ Command-Line Arguments (Advanced Usage)
You can manage the background scheduler daemon directly from the CLI without entering the interactive menu:

* **Check daemon status:**
  ```powershell
  python main.py --status
  ```
* **Start the background daemon:**
  ```powershell
  python main.py --start
  ```
* **Stop the background daemon:**
  ```powershell
  python main.py --stop
  ```

---

## ✨ Features

1. **Interactive CLI Menu Interface**  
   An intuitive terminal menu to add, list, delete, enable, and disable alarms seamlessly.
   
2. **True Asynchronous Background Scheduler Daemon**  
   The scheduler (`scheduler_daemon.py`) runs as a detached background process. Once started, you can close the CLI application or your terminal, and the alarms will continue to track and trigger in the background.

3. **Custom MP3 Audio Playback**  
   When an alarm triggers, it automatically plays the audio file located in the `models` folder (`models/audio.mp3`) using:
   * **Windows:** Native Windows Multimedia API (`winmm.dll` via `ctypes`) for hardware-level, zero-dependency MP3 playback.
   * **macOS/Linux:** Subprocess fallbacks to system players (`afplay`, `mpg123`, `mplayer`, or `paplay`).
   * **Fallback:** High-frequency double-beeps or terminal bells if no audio driver/MP3 file is found.

4. **Robust Database Storage**  
   Alarms are saved persistently in a JSON database (`alarms.json`), tracking properties such as target dates, times (12-hour AM/PM format), and current enabled/triggered statuses.

5. **Self-Healing Process Management**  
   * Handles Windows-specific job object breakaway, ensuring the background scheduler doesn't terminate when its parent shell is closed.
   * Employs non-blocking process locking (`msvcrt` on Windows / `fcntl` on Unix) to prevent multiple scheduler instances from running concurrently.

---

## 📝 Development Note

Most of the initial codebase for this project was generated using AI assistance, but significant effort and time went into debugging, refining execution logic, and implementing critical fixes for cross-process communication, file locking, and process isolation.

