#!/bin/sh
cd "$(dirname "$0")" || exit 1
APP_DIR="$(pwd)"
LOG_FILE="$APP_DIR/LOG.log"

ParasytePath="/mnt/SDCARD/.tmp_update/lib/parasyte"
PythonBin="/mnt/SDCARD/.tmp_update/bin/parasyte/python2"

export PYTHONPATH="$ParasytePath/python2.7:$ParasytePath/python2.7/site-packages:$ParasytePath/python2.7/lib-dynload:$APP_DIR"
export PYTHONHOME="$ParasytePath/python2.7:$ParasytePath/python2.7/site-packages:$ParasytePath/python2.7/lib-dynload"
export LD_LIBRARY_PATH="$ParasytePath:$ParasytePath/python2.7:$ParasytePath/python2.7/lib-dynload:${LD_LIBRARY_PATH:-}"
export SDL_VIDEODRIVER="${SDL_VIDEODRIVER:-fbcon}"
export PYGAME_HIDE_SUPPORT_PROMPT=1
export HOME="$APP_DIR"

rm -f "$APP_DIR/sysinfo.pyc"

if [ ! -x "$PythonBin" ]; then
  echo "Binario python2 nao encontrado em $PythonBin" > "$LOG_FILE"
  exit 1
fi

"$PythonBin" "$APP_DIR/main.py" > "$LOG_FILE" 2>&1
