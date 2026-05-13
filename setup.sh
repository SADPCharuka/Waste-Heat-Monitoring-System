#!/usr/bin/env bash
set -e

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$PROJECT_DIR"

python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

cat <<MSG

Setup complete.

1. Activate env:
   source .venv/bin/activate

2. Optional sensor libs for Raspberry Pi INA219:
   pip install adafruit-blinka adafruit-circuitpython-ina219

3. Start app:
   python run.py

Open in browser:
   http://<raspberry-pi-ip>:8000
MSG
