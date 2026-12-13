# HL Top

Lightweight `htop`-inspired system and process monitor built with Python 2 and Pygame for portable Linux handhelds (`640x480`).

## Features

- **Hardware & System Overview:** Real-time CPU usage with sparkline history, RAM and disk stats, battery percentage/status with dot bar, network throughput (`NET`, `DL`, `UL`), temperature, frequency, load average, uptime, and task counts.
- **Process Management:** Scrollable process list with sorting (`CPU`, `MEM`, `PID`, `NAME`, ascending/descending), quick filters (`ALL`, `PY`, `RETRO`, `SH`, `SDL`), kernel thread toggle, process details modal, and graceful termination or forced `SIGKILL`.
- **Themes & Persistence:** 12 color palettes saved automatically in `hltop_config.json`.
- **Optional Background Music:** Loops `music.mp3` from the app folder when present (initialized at `48000 Hz` with fallback rates) and supports muting/unmuting.
- **Input Logging:** Logs `KEYDOWN`, `JOYBTN`, `JOYHAT`, and `JOYAXIS` events to `LOG.log` with automatic size trimming.

## Controls

| Input | Action |
| :--- | :--- |
| `Up` / `Down` | Navigate process list |
| `X` (or `X` twice) | Close process (`X` twice toggles/confirms `SIGKILL`) |
| `Y` | Mute or unmute `music.mp3` (if present) |
| `L2` / `Tab` | Cycle and save color theme |
| `L` | Cycle sort column and direction |
| `R` | Show or hide kernel threads |
| `R2` / `Backspace` | Cycle process filter |
| `Start` | Open selected process details |
| `Select` | Open or close controls help modal |
| `B` | Back / Cancel / Quit |
## Usage

1. Extract the app folder (`HLtop`) to your handheld's apps directory.
2. Optionally place a `music.mp3` file in the same folder for background audio.
3. Launch **HL Top** directly from your handheld menu/launcher.
4. 
