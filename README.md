# HL Top

System and process monitor built with Python + Pygame for **640x480** displays at **15 FPS**, designed for **Mini Plus** and **Mini** running **Onion OS**.

## Installation (No Releases)
This project **does not provide GitHub Releases**. To install:
1. Download the source code directly from the repository (**Code -> Download ZIP** or `git clone`).
2. Copy the app folder (containing `main.py` and `sysinfo.py`) into the **`apps`** directory on the SD card of your handheld running **Onion OS**.

## Audio (No Music by Default)
No music files are included in the repository by default. If you want background audio, place your own `music.mp3` file inside the app folder and toggle mute/unmute with **Y**.

## Features
* Real-time monitoring for CPU, RAM, storage, battery, network, and running processes.
* 12 color palettes automatically saved in JSON (**L2** or **Tab**).
* Process sorting (**L**), quick filter (**R2** / **Backspace**), toggle kernel threads (**R**), process details (**Start** / **Enter**), and process termination (**X** / double **X** for `SIGKILL`).
* Custom font support (`fonte.ttf`, `HackNerdFontMono-Regular.ttf`, `HackNerdFont-Regular.ttf`, or `font.ttf`) inside the app folder, with automatic fallback.

## Controls
* **Up / Down:** navigate the process list
* **Start / Enter:** view details for the selected process
* **X (or 2x X):** kill process (`SIGTERM` / `SIGKILL`)
* **Y:** mute/unmute `music.mp3` (when placed in the app folder)
* **L2 / Tab:** cycle and save color theme
* **L:** cycle sort mode and direction (`CPU`, `MEM`, `PID`, `NAME`)
* **R:** hide or show kernel threads
* **R2 / Backspace:** cycle quick filter (`ALL`, `PY`, `RETRO`, `SH`, `SDL`)
* **Select:** open or close the shortcuts screen
* **B:** back / cancel / quit
