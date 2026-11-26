# One-time setup on Windows (PowerShell): makes .venv in the repo root and installs the Python packages.
# Run:  powershell -ExecutionPolicy Bypass -File setup\setup_windows.ps1
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
$py = (Get-Command py -ErrorAction SilentlyContinue)
if ($py) { $cmd = "py"; $arg = "-3" } else {
  $py = (Get-Command python -ErrorAction SilentlyContinue)
  if (-not $py) { Write-Host "Install Python 3.9+ from https://www.python.org/downloads/ (tick 'Add to PATH')"; exit 1 }
  $cmd = "python"; $arg = ""
}
& $cmd $arg -m venv .venv
& .\.venv\Scripts\python.exe -m pip install --upgrade pip -q
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt -q
& .\.venv\Scripts\python.exe -c "import cv2, sklearn, numpy; print('OK: OpenCV', cv2.__version__)"
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) { Write-Host "Optional: install ffmpeg (winget install Gyan.FFmpeg) for the join/convert commands in the docs." }
Write-Host "Run scripts with: .venv\Scripts\python.exe skills\real3d-explainer-shorts\scripts\score_render.py VIDEO.mp4"
