# Kdenlive Auto-Blur Tool

<img src="kdenlive-blur-gui.png" width="96" align="right" alt="icon">

Detects, tracks and blurs **people and vehicles** – optionally also **faces and license plates** – in your footage – and puts the result straight
into your **Kdenlive project** as normal, editable tracking effects.

You cut your video in Kdenlive as usual, save the project, open it in this tool and press *Start*.
The tool finds the people and vehicles only in the parts of the video that are really used on the
timeline, and writes a **copy** of your project in which each of them has a pixelate/blur effect that
follows them. Open the copy in Kdenlive, check it, fix what you want by hand, render.

> **Please check the result.** Automatic detection is good but never perfect: people far away,
> partly hidden or in unusual poses can be missed. Always review the video before you publish it.

## Sample

Here is a sample video showing the auto-blur functionality in action:

![Sample](assets/sample.gif)

## Features

* **Works on your existing project.** Any number of clips and tracks, already cut and edited.
  Your project is never overwritten; the result is saved as `<name>_edited.kdenlive`.
* **Only analyses what is needed.** Parts of the source files that are not on the timeline are skipped.
* **Time range.** Process just a part of the timeline (for a quick test) or everything.
* **Stop and continue.** *Cancel & Save Progress* saves what is done so far; the tool then sets up
  the next run so you can continue from that timestamp later.
* **Native Kdenlive effects.** One tracking effect per detected object (`opencv.tracker`), cut into
  short blocks so the effect only exists where somebody is visible. Everything stays editable.
  Audio and picture of cut clips stay grouped.
* **Clean, editable keyframes.** If the tracker splits one person or vehicle into several tracks, they are
  joined into a single effect and short holes are bridged, so the blur does not drop out for a moment. Steady
  movement is reduced to a few keyframes (adjustable under *Keyframe Thinning*), which makes manual fixes easy.
* **Existing effects are respected.** Clips that already have a tracker effect are left alone
  (or redone, your choice), so your manual work is safe.
* **Merge effects between projects.** Copy the blur effects (and the cuts they need) from an earlier project -
  for example a one-clip project - into a bigger edit that uses the same video files.
* **Whole objects or only the sensitive part.** *Persons* can be `yes` (blur the whole person), `no` or `faces only`;
  *Vehicles* can be `yes` (blur the whole vehicle), `no`, `license plates only` or `auto`. They end up as the same normal,
  editable tracking effects. See *Faces and license plates* below.
* **Live preview** with boxes, track IDs, detection confidence, timeline position, progress and time remaining.
* **False-alarm filters** against shadows and reflections: extra confidence for persons, track confirmation, minimum track length and a shape check.
* **Check video mode.** Alternatively, render a quick `.mkv` with the blur burned in (with the
  original audio) straight from a video file – handy for testing the detection settings.
* **Fast on Intel graphics** (OpenVINO), also runs on CPU and NVIDIA GPUs.
* Adjustable confidence, image size, blur type/strength, minimum object sizes, and more.

## Installation

### Easy way: packages

Download the file for your system from the **Releases** page.

| System | File | Install |
|---|---|---|
| Debian, Ubuntu, Mint… | `kdenlive-blur-gui_<version>_all.deb` | `sudo apt install ./kdenlive-blur-gui_<version>_all.deb` |
| Fedora | `kdenlive-blur-gui-<version>-1.fcXX.noarch.rpm` | `sudo dnf install ./kdenlive-blur-gui-<version>-1.fcXX.noarch.rpm` |
| Windows 10/11 | `kdenlive-blur-gui-setup-<version>.exe` | double-click (per-user, no admin rights needed) |
| macOS, Apple silicon (M1 and newer) | `Kdenlive-Auto-Blur-Tool-<version>-macos-arm64.dmg` | open the disk image, drag the app onto *Applications* |
| macOS, Intel | `Kdenlive-Auto-Blur-Tool-<version>-macos-x86_64.dmg` | same |

The packages are small. On the **first start** the tool notices that its Python components
(PyTorch, Ultralytics, OpenCV, …) are missing and offers to download them into a **private folder in
your home directory** – nothing is installed system-wide, you only need an internet connection once.
Download size: about 1 GB (CPU / Intel GPU) – a lot more for the NVIDIA option.

The installers also take care of the system parts: Python 3.10+, Tk (the window toolkit) and the
Python `venv` module. For the check-video mode `ffmpeg` is recommended.

**macOS:** the app brings its own Python (3.12 with Tk), so nothing has to be installed first. The downloads
are not notarized by Apple unless the release notes say so, so macOS may refuse the first start with "the developer
cannot be verified": open *System Settings > Privacy & Security*, scroll down and click **Open Anyway**, or run once in the
Terminal `xattr -dr com.apple.quarantine "/Applications/Kdenlive Auto-Blur Tool.app"`. macOS asks once for access to the
folders with your projects and videos - allow it. On Apple silicon choose **Execution Device** `mps` (the Apple GPU, preselected);
Intel Macs use `cpu`. `ffmpeg` (check-video mode) comes from Homebrew: `brew install ffmpeg`. The Intel build uses the
last PyTorch version that still supports Intel Macs. The Dock and menu bar show the name *Python* instead of the
tool's name - this is cosmetic.

### Manual installation (step by step)

Use this if you do not want the packages, or you are on another system. You need
**Python 3.10 or newer** with **Tk**, the **venv** module, and (only for the check video) **ffmpeg**.

#### 1. System components

**Debian / Ubuntu / Linux Mint**
```bash
sudo apt update
sudo apt install python3 python3-tk python3-venv ffmpeg git
```

**Fedora**
```bash
sudo dnf install python3 python3-tkinter ffmpeg-free git
# ffmpeg-free is enough for the check video. For the full ffmpeg enable RPM Fusion and install "ffmpeg" instead.
```

**Windows 10/11**
1. Install Python 3.12 from <https://www.python.org/downloads/> (or `winget install -e --id Python.Python.3.12`).
   Keep the options *tcl/tk and IDLE* and *py launcher* ticked.
2. For the check video: `winget install Gyan.FFmpeg`.

#### 2. Get the tool
```bash
git clone https://github.com/YOUR-USER/kdenlive-blur-gui.git
cd kdenlive-blur-gui
```
(or download the ZIP from GitHub and unpack it). The whole program is the single file `kdenlive_blur_gui.py`.

#### 3a. Start it – components are installed for you
```bash
python3 kdenlive_blur_gui.py        # Windows: py kdenlive_blur_gui.py
```
A window explains what is missing and offers to download it into a private environment
(`~/.local/share/kdenlive-blur-gui/venv`, on Windows `%LOCALAPPDATA%\KdenliveBlurApp\venv`).
Choose **CPU / Intel GPU** unless you have an NVIDIA card and know you want CUDA.
Afterwards the tool restarts itself inside that environment; from then on it just starts.

To repair or update that environment at any time: `python3 kdenlive_blur_gui.py --install-deps`.

#### 3b. Or install the components yourself
```bash
python3 -m venv ~/kdenlive-blur-venv
. ~/kdenlive-blur-venv/bin/activate              # Windows: kdenlive-blur-venv\Scripts\activate

# smaller CPU / Intel-GPU build of PyTorch (skip this line for the default build, e.g. NVIDIA on Linux):
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu

pip install -r requirements.txt
python kdenlive_blur_gui.py
```
For NVIDIA on Windows install the CUDA build of PyTorch first using the selector on
<https://pytorch.org/get-started/locally/>, then the last two lines.

> Why not the distribution's `python3-opencv`? Fedora's build cannot decode H.264/HEVC video
> (as produced by phones and action cameras). OpenCV from PyPI brings its own decoders.

#### 4. Intel graphics (optional, recommended on Intel hardware)
The default device `intel:gpu` uses OpenVINO. It needs the Intel compute runtime:
`sudo apt install intel-opencl-icd` (Debian/Ubuntu) or `sudo dnf install intel-compute-runtime` (Fedora);
package names can differ between releases. On the first run the model is converted automatically.
If it does not work for you, set **Execution Device (Hardware)** to `cpu` (or `cuda:0` for NVIDIA) in the *Advanced Configuration* tab.

The YOLO model file is downloaded automatically the first time it is needed, so the first run needs internet access.

## Using it

### Prepare in Kdenlive
1. Edit your video as usual: cut, arrange, add titles… Anything on the **video tracks** of the
   active sequence is analysed.
2. Save the project. Keep the original media files where Kdenlive found them
   (the tool also finds videos that lie next to the project file or in its sub-folders; otherwise it asks for the folder).

### Run the tool
1. **Mode** `kdenlive`, then **Browse…** and pick your `.kdenlive` file.
   The output name `<name>_edited.kdenlive` is suggested automatically.
2. *(optional)* **Media Folder** – normally not needed. The tool looks for every video by name at the stored path, in the
   **folder of the project file**, in that folder's sub-folders (two levels deep) and in the folder where it found an
   earlier video. Only if a video is still missing, it asks you for the folder in a dialog (the choice is remembered in
   this field). Use the field yourself to point the tool to another place from the start.
3. *(optional)* **Start / End time** – timeline time as `HH:MM:SS`, as shown in Kdenlive. Leave
   *Start* empty to begin at the start, leave *End* empty to continue to the end. A short range
   is the best way to try out your settings.
4. Choose **Persons** (`yes`, `no`, `faces only`) and **Vehicles** (`yes`, `no`, `license plates only`, `auto`), and press **Start Processing & Generation**.
5. Open the `…_edited.kdenlive` file in Kdenlive, review, adjust, render.

While running, the status line shows the timeline position, the source file and time, and the speed.
The **Preview Interval** field (seconds, decimals allowed, `0` = off) controls how often the preview
image is updated; a lower value costs a little speed.

### Stop and continue later
Press the red **Cancel & Save Progress** button. The tool stops after the current frame, saves the project
with everything found so far, and prepares the next run: the saved project becomes the input and the
start time is set to where it stopped (the name counts up: `_edited2`, `_edited3`, …). Just press Start
again whenever you like.

### Existing tracker effects
*Advanced Configuration* tab → **Existing Tracker Effects**:
`keep` (default) leaves clips that already have a tracker effect completely untouched,
`replace` removes the old tracker effects of clips in the processed range and creates new ones.

### Merge effects from another project
The **Merge Effects** tab copies blur effects - and the cuts they need - from a *source* project into a *target*
project. The effects belong to the **time in the source video**, so the target may use completely different video
files and tracks. Typical use: you anonymised one video in a small project and now want the same blur in the big
project that contains all your original clips.

1. Choose the **source** (has the effects) and the **target** (receives them). An output name
   `<target>_merged.kdenlive` is suggested. **Preview** shows what would happen without writing anything.
2. Choose the **method** (the default is *by timeline time*):
   * **by timeline time** (default) - time 0 of the source video is placed at the position *Starts at* on the target's
     timeline (default 00:00:00), and the effects go onto whatever clips lie there - on all video tracks or only
     the chosen *Target track*. **All videos and tracks of the source are copied** (*Source video*: `(all videos)`,
     the default): a source with a single video, e.g. a rendered edit, uses that video's own time; a source with
     several videos or tracks places each video where the source project has it. Pick one video in the list to
     copy only its effects. The keyframes are re-timed for every clip. The effects stop where the target has no
     clips any more; if the target is shorter than the source, the rest is skipped and reported.
   * **Cuts in target files** (only with *by timeline time*): if you rendered the source video from the target
     project and *later* cut footage out of the middle of one of its files, the video still contains that footage and
     runs ahead of the timeline from the cut on. `auto` (default) compares the video's length with the target's
     timeline and puts such cuts back for the mapping if that fits better; `undo` / `keep` force it either way.
     The preview shows the lengths it compared. Effects that lie in the removed footage are skipped.
   * **Same files** (only with *by timeline time*, on by default): if a video of the source is *also used in the
     target* (same path or same unique file name), its effects are copied exactly by file - they land on the same
     frames of that file, no matter how the two projects are cut or positioned. Only source videos that do not exist
     in the target (for example a rendered video of the whole edit) are placed by the timeline. The preview tells how
     many videos were matched. Untick the box to force the pure timeline method. A *Starts at* value other than
     00:00:00 also switches it off.
   * **pair video files (advanced)** - only for the special case that the source video is a copy of *one specific
     file* of the target (for example a re-encoded version of one chapter). It is paired with one video file of the
     target: automatically if the path or file name matches, or choose the *Target video* by hand. Target time =
     source time + *Offset* (default 0). The effects stop where the target video ends.
   For a rendered video of the whole edit, use the default.
3. **Merge & Save** cuts the target's clips where the effects start and end, adds the effects and cuts the grouped
   audio clips to match. Where only a part of a clip is covered, only that part gets effects.

The tab remembers your files, folders and options for the next start. Nothing is removed from the target, and neither project file is overwritten. *Blur already in target* controls clips
that already have blur effects (`keep` = they stay as they are, `replace` = overwritten where effects are copied);
*Copy* `blur` only copies blur effects, `all` also copies other simple effects. A clip in the target that carries
other effects is not cut; the blur effects are added on top of it. Only effects are copied - the tool never deletes
content from the target, so cuts that merely remove parts of the video are not transferred.

### Faces and license plates
The **Persons** and **Vehicles** boxes decide what is blurred, and the options exclude each other on purpose:
`Persons = faces only` blurs just the faces and **not** the persons; `Vehicles = license plates only` blurs just the plates
and **not** the vehicles. With `yes` the whole person / vehicle is blurred (no separate face or plate detection is needed).
Both modes (`kdenlive` and `mkv`) support them.

* **Vehicles = auto** is meant for vehicles with people inside. It combines three layers:
  1. the **license plate** of every vehicle (searched inside the vehicle, see below),
  2. the **faces inside the vehicle**: every vehicle is cut out, enlarged up to 3 times and searched for faces, so small faces
     behind a windshield are found,
  3. the **whole vehicle**, as a safety net, as soon as its box is as tall as the share of the video height set under
     *Size Filtering Thresholds -> Auto mode* (default 30 %, about 320 px in a 1080p video: from there on the occupants are
     recognisable, and detectors often miss faces behind glass). Once a vehicle is that large it stays blurred until it is
     clearly smaller (below 80 % of the limit), so the blur does not flicker. Set the value to **110** to switch this layer off:
     then only plates and faces inside the vehicles are blurred.

  `Persons` still decides separately about persons outside of vehicles (`faces only` also covers faces outside; a face that was
  found inside a vehicle is not blurred twice). The tail and lead buffers and the track joining work as for the other tracks.
  Movement is not used on purpose: with a moving camera a parked and a moving car both move in the picture.
* **False faces:** the face model sometimes takes the front of a car (headlights, grille) for a face. Faces on a vehicle are
  therefore checked against the vehicle: a face must be narrower than *Face on a vehicle: max. width* (default 35 % of the
  vehicle width, Settings -> Face & License Plate Detection) and sit in the upper part of the vehicle. Thin slivers
  (width/height below 0.4 or above 1.6) are never accepted as faces.
* **False plates:** the plate model sometimes reports a whole car as a plate. A plate inside a vehicle must be narrower
  than *Plate on a vehicle: max. width* (default 50 %, relaxed for vehicles cut off by the picture border), much lower than
  the vehicle and not higher than wide.
* **Faces:** OpenCV YuNet (MIT license). **Plates:** a YOLO11n plate model by MorseTech Lab (AGPL-3.0), meant for
  European-style plates. Both models are downloaded automatically on first use (needs internet) into the tool's
  `models` folder; there is nothing extra to install.
* Only rectangles are detected: **no text recognition**, plate numbers are never read or stored.
* Tune them under **Settings -> Face & License Plate Detection**: confidence, box enlargement and the plate input size
  (1280 default; 1920 finds smaller, more distant plates but is slower).
* **Plates are searched inside the detected vehicles** (Settings -> *Search license plates: in vehicles*, the default).
  Each car is cut out and enlarged for the plate model, which is much faster than searching the whole frame and finds
  small, distant plates better. The vehicle detector runs automatically for this, even though the vehicles themselves
  are not blurred (Vehicles = `license plates only`). Every plate is tied to its vehicle, so a plate missed for a few frames stays one track.
  *whole frame* keeps the old search over the full picture (slow).
* **Speed:** on Intel hardware (Device = `intel:gpu`) the plate model is exported to OpenVINO once and runs on the Intel
  GPU like the main model; otherwise it runs on the CPU (or CUDA). The face model (YuNet) runs on the Intel GPU
  through OpenVINO as well when Device is `intel:*` (Settings -> *Face detector runs on: auto*; `cpu` forces OpenCV on the CPU).
  In the first 30 frames the result is compared with OpenCV's own; if they clearly disagree, the CPU detector takes over.
* **Tail buffer for the plate search:** when a vehicle is no longer detected (it is passing, or leaving the picture), its
  search area is kept for as many frames as the *Tail Buffer Extension* is set to and follows the last movement of the vehicle.
  A plate that is still visible in those frames is found and stays part of the same track.
* **Minimum sizes** (Settings -> *Size Filtering Thresholds*): smaller faces / plates are ignored, because they are not
  readable anyway and are mostly false alarms. Defaults: plates 25 px height / 200 px² area, faces 20 px height /
  150 px² area (measured on the detection itself, without the extra margin). Set a value to 0 to switch it off.
  Choose the plate height with care: a plate that is 25 px high is already large in a 1080p video; distant plates are
  often only 10 to 15 px high.
* The detectors run on every frame, so a run with plates takes longer than persons/vehicles alone.
* The detectors can miss small, distant, blurred, reflected or oblique faces and plates. **Always check the whole
  result** before publishing.

### Check video (`mkv` mode)
Select **Mode** `mkv` and a normal video file. The tool renders a standalone `.mkv` with the blur burned in
and the original audio (needs `ffmpeg`). The time range fields then refer to the video's own time.
This mode does not touch any Kdenlive project.

### Dry run without the window
```bash
python3 kdenlive_blur_gui.py project.kdenlive [media_folder] [start] [end]
```
prints which parts of which files would be analysed, and how many frames that is.

## What the tool changes in your project

Only the clips on the **video tracks** and their grouped **audio** clips are touched:
a clip is split into pieces where somebody is detected, and each piece with detections gets one tracker
effect per object. The picture on the timeline is frame-for-frame the same as before; all other
tracks, transitions, effects, the project bin and other sequences stay as they are.
Clips with other effects on them are not split – the tracker effects are added on top of the whole clip.
Not handled (skipped with a note): clips with changed speed, nested sequences, title/colour clips,
and clips whose picture size differs from the project size (a warning is shown).

## Settings and files

| What | Linux | Windows | macOS |
|---|---|---|---|
| Settings (`settings.json`) | `~/.config/kdenlive_blur_gui/` | `%APPDATA%\KdenliveBlurApp\` | `~/.config/kdenlive_blur_gui/` |
| Downloaded Python components | `~/.local/share/kdenlive-blur-gui/venv` | `%LOCALAPPDATA%\KdenliveBlurApp\venv` | `~/Library/Application Support/kdenlive-blur-gui/venv` |
| YOLO model files (downloaded on first use) | `~/.local/share/kdenlive-blur-gui/models` | `%LOCALAPPDATA%\KdenliveBlurApp\models` | `~/Library/Application Support/kdenlive-blur-gui/models` |
| Log file (Windows, started from the Start menu) | – | `%LOCALAPPDATA%\KdenliveBlurApp\app.log` | – |

**Uninstall:** remove the package (`sudo apt remove kdenlive-blur-gui` / `sudo dnf remove kdenlive-blur-gui` /
Windows *Apps & features* / on macOS drag the app to the Trash), then delete the folders above if you want to get the space back.

## Checking the synchronisation

If boxes run ahead of or behind the objects in a long video, measure which picture each program takes for one position
(clip time in seconds, at a spot where the picture moves):

```bash
python3 tools/sync_check.py GX037701.MP4 561.4                # add --from-start to read the whole file up to there
```

It lists holes in the time stamps and the frame offset of the tool, of a jump by frame number and of `melt` (Kdenlive's
engine) compared to ffmpeg.

## Troubleshooting

| Problem | What to do |
|---|---|
| "Python's Tk module is missing" | Debian/Ubuntu: `sudo apt install python3-tk` · Fedora: `sudo dnf install python3-tkinter` |
| "Could not create the Python environment" | Debian/Ubuntu: `sudo apt install python3-venv` |
| Download of components fails | Check the internet connection and start the tool again – it resumes. Details: `python3 kdenlive_blur_gui.py --install-deps` in a terminal. |
| "No matching distribution found" / the components do not install (very new Python, e.g. on a freshly released Fedora) | The tool now tries every other installed Python (3.10 - 3.13) automatically and rebuilds a broken private environment. If none is installed: `sudo dnf install python3.12 python3.12-tkinter` (Fedora) or the equivalent for your system, then run `python3 kdenlive_blur_gui.py --install-deps`. |
| `libGL.so.1` / `libglib` error | `sudo apt install libgl1 libglib2.0-0` (Fedora: `sudo dnf install mesa-libGL`) |
| "ffmpeg was not found" (check video) | Debian: `sudo apt install ffmpeg` · Fedora: `sudo dnf install ffmpeg-free` · Windows: `winget install Gyan.FFmpeg` · macOS: `brew install ffmpeg` |
| macOS: "the Apple GPU (mps) is not available" | Set **Execution Device** to `cpu` (Intel Macs have no Apple GPU). |
| "Download failure" for a YOLO model | The model is downloaded from GitHub on first use. Check internet/firewall, or download the `.pt` file from <https://github.com/ultralytics/assets/releases> and put it into the `models` folder above. |
| "Source video(s) not found" | The folder of the project file and its sub-folders were searched already. Select the folder that contains the project's videos when the tool asks, or set **Media Folder** yourself. |
| Intel GPU not used / error on first run | Install the Intel compute runtime (see above) or set **Execution Device (Hardware)** to `cpu`. |
| One person gets several separate effects / the blur flickers | Raise **Join Track Fragments** (max gap in frames) in the *Advanced Configuration* tab. Lower it if two different people get joined. |
| The blur starts one or two frames too late on an object (often right at the start of a clip, e.g. after a cut) | Raise **Lead Buffer Extension** (Advanced Configuration, default 2). It adds boxes *before* the first detection - the detector often misses an object in its very first frame, and the tracker confirms a new object one frame late. *Join Track Fragments* cannot help here: it only connects two tracks, and there is none before the start. |
| In a long video the boxes run one frame ahead of the objects in some parts (short cuts of the same scene are fine) | Fixed in 1.1.0: Kdenlive's engine converts a time such as `00:09:21.336` to a frame by cutting off hours and minutes separately, so times computed as seconds x frame rate were applied one frame early in some minutes of a clip. The tool now writes plain frame numbers and reads times exactly as MLT does. Process the **original project** again. |
| The box of a car sits beside the car for a few frames, mostly right after it appears or before it leaves | Open the *Advanced Configuration* tab and set **Keyframe Interpolation** to `linear` (default since 1.4.1). `smooth` (the behaviour of versions up to 1.4.0) draws a curve through the keyframes that also looks at the invisible "off" keyframes at the start and end of a track and can swing far off the object there. |
| Too many keyframes, or the blur lags on a sharp turn | **Keyframe Thinning**: a higher value gives fewer keyframes, a lower value (e.g. 2) follows fast turns more closely, `0` writes one keyframe per frame. |
| Shadows (or reflections) are blurred as if they were people | Open the *Advanced Configuration* tab, section **False-Alarm Filters**, and start with the preset `moderate` (then `strong`). The live preview shows the confidence next to every box, so you can see what shadows score. Raise the values step by step: every stricter value also risks missing a real person. A larger model (e.g. `yolo11m.pt` or `yolo11x.pt` instead of the small one) and a larger *Image size* (960 or 1280) often separate shadows from people better, at the cost of speed. In the Kdenlive project every object is its own effect, so a stray shadow can also simply be deleted there. |
| Blur sits slightly off at a cut | Increase **Tail Buffer Extension** or lower the **Confidence Threshold** in the *Advanced Configuration* tab; fine-tune by hand in Kdenlive. |

## Building the packages

### With GitHub (all platforms at once)

The workflow `.github/workflows/release.yml` builds every installer in the cloud:
Linux `.deb` and `.rpm`, the Windows setup, and the macOS disk images for Apple silicon and Intel.

1. Raise `__version__` in `kdenlive_blur_gui.py` and commit.
2. Create and push a tag with the same number: `git tag v1.4.0 && git push origin v1.4.0`.
3. The workflow builds everything and attaches it, with a `SHA256SUMS.txt`, to a **draft release**. Check the
   files, then publish the release on GitHub.

*Actions > Build installers > Run workflow* builds the installers without creating a release; the files are then
available as artifacts at the bottom of the run page. The workflow refuses a tag that does not match `__version__`.

**macOS signing (optional).** Without any setup the macOS app is only ad-hoc signed and users have to confirm the first
start (see *Installation*). With an Apple Developer account (99 USD/year) the app is signed and notarized, so macOS opens it
without a warning. Add these *repository secrets* (Settings > Secrets and variables > Actions):

| Secret | Content |
|---|---|
| `MACOS_CERTIFICATE` | the *Developer ID Application* certificate exported as `.p12`, encoded with `base64 -i certificate.p12` |
| `MACOS_CERTIFICATE_PASSWORD` | the password of the `.p12` file |
| `MACOS_SIGN_IDENTITY` | e.g. `Developer ID Application: Your Name (TEAMID)` |
| `APPLE_ID`, `APPLE_TEAM_ID`, `APPLE_APP_PASSWORD` | Apple ID, team ID and an app-specific password (appleid.apple.com) for the notarization |

Before the installers are built, the workflow runs `tests/smoke_test.py` (and a check for undefined names). You can run
it yourself: `python3 tests/smoke_test.py`.

### By hand

Run these from a clone of the repository (the `LICENSE` file in the repository root is included in the packages).

```bash
# Debian / Ubuntu  (needs dpkg-deb)
./packaging/linux/build-deb.sh
#   -> dist/kdenlive-blur-gui_<version>_all.deb

# Fedora  (sudo dnf install rpm-build desktop-file-utils)
./packaging/linux/build-rpm.sh
#   -> ~/rpmbuild/RPMS/noarch/kdenlive-blur-gui-<version>-1.<dist>.noarch.rpm

# Windows setup, built on Linux or macOS  (needs NSIS: sudo apt install nsis / sudo dnf install mingw32-nsis / brew install makensis)
./packaging/windows/build-nsis.sh
#   -> dist/kdenlive-blur-gui-setup-<version>.exe

# macOS, on a Mac  (arm64 = Apple silicon, x86_64 = Intel; default: this Mac's architecture)
./packaging/macos/build-macos.sh arm64
./packaging/macos/build-macos.sh x86_64
#   -> dist/Kdenlive-Auto-Blur-Tool-<version>-macos-<arch>.dmg
```
The version number is `__version__` in `kdenlive_blur_gui.py`; the build scripts read it from there. The macOS
build downloads a fixed Python 3.12 (python-build-standalone, checked against a SHA-256 sum) and packs it into the
app together with the script; `packaging/macos/smoke-test.sh` checks the result.

## License

The Kdenlive Auto-Blur Tool is free software, licensed under the **GNU Affero General Public License, version 3 or
later** (AGPL-3.0-or-later, see `LICENSE`).

It uses these components, which are installed or downloaded separately and keep their own licenses (Ultralytics YOLO and the license plate model are AGPL-3.0 as well; the YuNet face model is MIT):
[Ultralytics YOLO](https://github.com/ultralytics/ultralytics) (AGPL-3.0, also for the model files it downloads),
[OpenCV](https://opencv.org) (Apache-2.0), [PyTorch](https://pytorch.org) (BSD-3-Clause),
[Pillow](https://python-pillow.org) (HPND), [OpenVINO](https://github.com/openvinotoolkit/openvino) (Apache-2.0).
The tool writes projects for [Kdenlive](https://kdenlive.org) (GPL); it is an independent project and not
affiliated with or endorsed by the Kdenlive team or KDE.

The tool writes projects for [Kdenlive](https://kdenlive.org) (GPL); it is an independent project and not
affiliated with or endorsed by the Kdenlive team or KDE.

## Development note

Parts of this program were written with the help of AI assistants and tested by the author on real footage.
Bug reports and pull requests are welcome.

## Author and contact

Copyright (c) 2026 **Dietmar Schnabel** - e-mail: dschnabel64@gmail.com.
Bug reports and ideas are welcome as GitHub issues.
