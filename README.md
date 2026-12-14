# HL Top

Lightweight `htop`-inspired system and process monitor built with Python 2 and Pygame for **Miyoo Mini** and **Miyoo Mini Plus** running **OnionOS** (`640x480`).

## Features

* **Hardware & System Overview:** Real-time CPU usage with execution history, RAM and disk stats, battery percentage/status with dot bar, network throughput (`net`, `lo`, `eth`), temperature, frequency, load average, uptime, and task counts.
* **Process Management:** Scrollable process list with sorting (`CPU`, `MEM`, `PID`, `NAME`, ascending/descending), quick filters (`ALL`, `PY`, `RETRO`, `SH`, `SDL`), kernel thread toggle, process details modal, and graceful termination or forced `SIGKILL`.
* **Themes & Persistence:** 12 color palettes saved automatically to `hltop_config.json`.
* **Optional Background Music:** Loops `music.mp3` from the app folder when present (initialized at `44100 Hz` with fallback rates) and supports mute/unmute.
* **Event Logging:** Logs `RESIZE`, `SCREEN`, `SOUND`, and `PROCESS` events to `LOG.log` with automatic size trimming.

## Controls

| Input | Action |
| :--- | :--- |
| `Up` / `Down` | Navigate process list |
| `X` (or `K` button) | Close process (`X` twice toggles/confirms `SIGKILL`) |
| `Y` | Mute or unmute `music.mp3` (if present) |
| `L2` / `Tab` | Cycle and save color theme |
| `L` | Cycle sort column and direction |
| `R` | Show or hide kernel threads |
| `R2` / `Backspace` | Cycle process filter |
| `Start` | Open selected process details |
| `Select` | Open or close controls help modal |
| `B` | Back / Cancel / Quit |

## Usage

1. Download `HLtop.zip` from the **Releases** page and extract the `HLtop` folder into the `App` directory on your Miyoo Mini / Miyoo Mini Plus SD card.
2. Optionally place a `music.mp3` file inside the `HLtop` folder for background audio.
3. Launch **HL Top** directly from the **Apps** menu in OnionOS.

## License

This project is licensed under the MIT License.
