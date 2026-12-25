# Handover: Kdenlive Auto-Blur Tool (state: version 1.1.0, 25 December 2026)

To continue in a new session, upload this file together with `kdenlive-blur-gui-1.1.0.zip` (the full repository).

## The project

- Author: Dietmar Schnabel, dschnabel64@gmail.com.
- License in this repository: AGPL v3 (`LICENSE`). Ultralytics and the plate model are AGPL-3.0 too.
- Main script: `kdenlive_blur_gui.py` (about 4,100 lines, Tk GUI). It detects objects in the videos of a Kdenlive project
  and writes editable `opencv.tracker` blur effects into a copy of the project. Mode `mkv` renders a check video instead.
- Other parts: `packaging/` (deb, rpm, Windows NSIS, macOS app/dmg), `.github/workflows/release.yml`,
  `tests/smoke_test.py`, `tools/sync_check.py`, `README.md`.

## User's setup

- Linux, Intel GPU (Device `intel:gpu`, OpenVINO). Python venv: `~/.local/share/kdenlive-blur-gui/venv`, OpenCV 5.0.0.
- Footage: GoPro, HEVC, 1920x1080, 29.97 fps, taken while cycling (moving camera). Projects with timelines of about 3 hours,
  clips of about 11:50 each, under `/mnt/backup/gopro/...`.

## Current state

Version 1.1.0 fixed a one-frame shift in long clips, and the user confirmed that it works. He is now running a more
extended test.

## What changed since the original version (1.0.3)

**Detection options**
- Persons: `yes` / `no` / `faces only`. Vehicles: `yes` / `no` / `license plates only` / `auto`.
- Faces: OpenCV YuNet. Runs on the Intel GPU through the OpenVINO runtime (self-check against OpenCV, CPU fallback).
- Plates: YOLO11n plate model (MorseTech), searched inside the detected vehicles, OpenVINO on Intel. The exported folder
  name must end in `_openvino_model`.
- Auto mode: plates + faces inside vehicles + the whole vehicle once its box reaches 30 % of the video height
  (110 % = off), with hysteresis (stays until below 80 % of that).
- Plausibility: a plate at most 50 % of the vehicle width, a face at most 35 % and in the upper part of the vehicle.
- Minimum sizes: plates 25 px high / 200 px², faces 20 px high / 150 px².

**Tracks and keyframes**
- Own tracker with speed prediction for faces and plates, stricter joining for them.
- Linear keyframe interpolation by default (`smooth` can still be selected); splines overshot next to the "off" keyframes.
- Lead buffer (2 frames) before the first detection, besides the tail buffer (3). The plate search continues in the tail
  frames after a vehicle is lost.

**Video and Kdenlive handling**
- Times are read exactly as MLT does (`floor(fps*h*3600) + floor(fps*m*60) + lrint(fps*s)`), and plain frame numbers are
  written. This was the cause of the shift.
- Frames are numbered by time stamp (`_TimedReader`), so missing frames in a file do not shift anything.
- Videos are also found next to the project file and in sub-folders (two levels), then the tool asks for the folder.
- The version is shown in the window title and printed by `--version`.

**Packaging**
- macOS support (arm64 and x86_64, own Python 3.12 inside the app) and a GitHub workflow that builds all installers into
  a draft release when a tag `v<version>` is pushed.

## Not verified or still open

- The GitHub workflow has never run on GitHub, and the macOS build never on a Mac.
- Conversion of boxes for a clip whose resolution differs from the project (added in 1.1.1) was never checked in Kdenlive.
- The minimum plate height of 25 px is provisional. It probably drops many distant but real plates; the user still wants
  to find the right values.
- The thresholds of auto mode and the plausibility limits have not been tuned on much footage.
- Faces on NVIDIA run on the CPU only.
- A plate is not searched before a vehicle is first detected.
- `packaging/linux` still has the placeholder `YOUR-USER` in the homepage URL (the workflow replaces it).
- The user's stored preference says MIT for what he controls, but this repository is AGPL v3. Clarify before changing it.
- Projects processed before 1.1.0 contain shifted times: process the original project again.

## How to work on it

- After a change: raise the version in the script, `packaging/linux/kdenlive-blur-gui.spec` and
  `packaging/windows/kdenlive-blur-gui.nsi`, run `python3 tests/smoke_test.py`, then build the zip.
- Functions used through the `ka` namespace must be listed in it. `tools/sync_check.py` carries a copy of
  `_TimedReader` (the smoke test checks both).
- MLT can be tested for real: `apt-get install melt python3-mlt`, then `/usr/bin/python3` with `import mlt7`.
- In the sandbox, the detection models could not be downloaded, so detection was tested with stand-ins only.
- The user wants the vehicle blurring to behave as in his first version, so do not change that behaviour without saying so.
- For a problem report, ask for: the processed `.kdenlive` file, a screenshot, the timeline time and the version.
  Compare the pictures themselves before drawing conclusions.
