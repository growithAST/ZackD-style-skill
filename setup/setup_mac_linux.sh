#!/usr/bin/env bash
# One-time setup on macOS or Linux: makes .venv in the repo root and installs the Python packages.
set -e
cd "$(dirname "$0")/.."
PY=$(command -v python3 || command -v python)
[ -z "$PY" ] && { echo "Install Python 3.9+ first: https://www.python.org/downloads/"; exit 1; }
"$PY" -m venv .venv
.venv/bin/python -m pip install --upgrade pip -q
.venv/bin/python -m pip install -r requirements.txt -q
.venv/bin/python -c "import cv2, sklearn, numpy; print('OK: OpenCV', cv2.__version__)"
command -v ffmpeg >/dev/null || echo "Optional: install ffmpeg (macOS: brew install ffmpeg) for the join/convert commands in the docs."
echo "Run scripts with: .venv/bin/python skills/real3d-explainer-shorts/scripts/score_render.py VIDEO.mp4"
