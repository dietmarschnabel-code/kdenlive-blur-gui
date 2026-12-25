# Changelog

All notable changes to **Kdenlive Auto-Blur Tool** are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

---

## [1.1.0] - 2026-12-25

### Added
- **Detection modes**:
  - Persons: `yes`, `no`, or `faces only` (OpenCV YuNet, running on Intel GPU via OpenVINO with CPU fallback).
  - Vehicles: `yes`, `no`, `license plates only` (YOLO11n plate model searched inside detected vehicles, OpenVINO on Intel), or `auto` (plates + faces inside vehicles + full vehicle once its box reaches 30% of the video height, with hysteresis down to 80% of that threshold).
  - Plausibility checks for faces (at most 35% of vehicle width, upper part of vehicle) and plates (at most 50% of vehicle width) as well as minimum sizes (plates: 25 px high / 200 px², faces: 20 px high / 150 px²).
- **Tracker & keyframes**:
  - Dedicated tracker with speed prediction and stricter joining for faces and license plates.
  - Linear keyframe interpolation as the new default (`smooth` spline interpolation remains selectable).
  - Lead buffer (2 frames before first detection) alongside the tail buffer (3 frames), with continued plate search in tail frames after a vehicle is lost.
- **Video & Kdenlive handling**:
  - Timestamp-based frame numbering (`_TimedReader`) so missing frames in a source file do not shift subsequent boxes.
  - Automatic search for source videos next to the project file and in two levels of sub-folders before prompting for a folder.
  - Version number shown in the window title and printed via `--version`.
  - Diagnostic tool `tools/sync_check.py` and smoke tests `tests/smoke_test.py`.
- **Installer & logging**:
  - Persistent installation log (`install.log` in the app data directory) and clearer error handling when CUDA is selected with a CPU-only PyTorch build.
  - Automated uninstall of existing CPU-only `torch`/`torchvision`/`torchaudio` packages before installing the CUDA build when selecting the NVIDIA option.
- **Packaging & documentation**:
  - macOS app/DMG build support (`arm64` and `x86_64` with bundled Python 3.12) and a GitHub Actions release workflow (`.github/workflows/release.yml`) triggered on `v<version>` tags.
  - Added animated sample (`assets/sample.gif`) to `README.md`.

### Fixed
- **Long-clip frame sync**: Time strings are now read using MLT's exact calculation (`floor(fps*h*3600) + floor(fps*m*60) + lrint(fps*s)`) and written as plain frame numbers, fixing the one-frame shift in long clips. (Projects processed before 1.1.0 contain shifted times and should be re-processed from the original project.)

---

## [1.0.3] - 2026-11-14

### Added
- Windows NSIS installer build script (`packaging/windows/kdenlive-blur-gui.nsi` and `build-nsis.sh`) and updated Windows installation instructions in `README.md`.

### Changed
- Improved Python dependency handling and updated packaging metadata and `README.md` for `1.0.3`.

---

## [1.0.2] - 2026-11-11

### Added
- False-alarm filter presets and configuration options (extra confidence for persons, track confirmation, minimum track length, and shape check) to reduce false detections from shadows and reflections.

### Fixed
- Fixed image source path in `README.md` and improved false-alarm filter descriptions.

---

## [1.0.1] - 2026-11-01

### Added
- **Merge effects** functionality to copy blur effects (and required cuts) from an earlier Kdenlive project into another edit using the same source videos.
- Keyframe management and track consolidation improvements, including UI options for **Join Track Fragments** and **Keyframe Thinning**.
- `LICENSE` file installation in the Debian package.

### Changed
- Switched license to **GNU Affero General Public License v3 (AGPL-3.0-or-later)** and corrected maintainer email formatting in `README.md`.

---

## [1.0.0] - 2026-11-01

### Added
- Initial public release of **Kdenlive Auto-Blur Tool** (`kdenlive_blur_gui.py`).
- Automatic detection and tracking of people and vehicles on used timeline clips, writing editable `opencv.tracker` effects into a copy of the `.kdenlive` project.
- Packaging scripts for Debian/Ubuntu (`.deb`), Fedora (`.rpm`), and Windows, plus icon generation script and application icon.
- Improved Windows startup, error handling, logging, and UI layout.
