#!/usr/bin/env python3
"""Quick checks that need neither a GUI nor models or videos:  python3 tests/smoke_test.py

 1. Every function the script calls through the `ka` namespace really exists there (a missing entry made a whole run
    fail at the very end, when the result was about to be saved).
 2. The module imports, and the post-processing chain (join, lead, tail) runs on sample tracks.
"""
import importlib.util
import os
import re
import sys
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "kdenlive_blur_gui.py")
src = open(SCRIPT, encoding="utf-8").read()

# 1. static check of the namespace
block = src[src.index("ka = types.SimpleNamespace("):]
block = block[:block.index(")\n")]
defined = set(re.findall(r"(\w+)=", block))
used = set(re.findall(r"\bka\.(\w+)", src))
missing = sorted(used - defined)
assert not missing, "used through ka but not defined in the namespace: %s" % missing
print("ka namespace ok (%d names)" % len(used))

# 2. import with stubs for the GUI toolkit and the YOLO library (and anything that is not installed)
for name in ("tkinter", "tkinter.ttk", "tkinter.filedialog", "tkinter.messagebox", "tkinter.scrolledtext", "ultralytics"):
    sys.modules[name] = mock.MagicMock()
sys.modules["ultralytics"].YOLO = object
for name in ("cv2", "PIL", "PIL.Image", "PIL.ImageTk", "numpy"):
    try:
        __import__(name)
    except ImportError:
        sys.modules[name] = mock.MagicMock()
spec = importlib.util.spec_from_file_location("kdenlive_blur_gui", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
ka = mod.ka
print("module imported, version", mod.__version__)

tracks = {
    "r0_vehicle_5": [(f, 100 + 10 * f, 200, 80, 60) for f in range(3, 12)],
    "r0_person_2": [(f, 50, 60 + f, 40, 90) for f in range(0, 8)],
    "r0_plate_2": [(f, 500 + 5 * f, 300, 40, 12) for f in range(10, 14)],
    "r0_carplate_101": [(f, 420 + 12 * f, 380, 60, 20) for f in range(5, 20)],
    "r0_face_3": [(f, 700, 200 + f, 40, 50) for f in range(2, 10)],
    "r0_carface_701": [(f, 520 + 6 * f, 420, 45, 55) for f in range(4, 16)],
    "r0_bigvehicle_5": [(f, 100, 100, 600, 400) for f in (3, 4, 5, 6, 40, 41, 42)],
}
conf = {k: [0.9, len(v)] for k, v in tracks.items()}
ka.consolidate_tracks(tracks, 20, conf=conf)
ka.confirm_tracks(tracks, conf, 0, 0.0)
ka.split_track_gaps(tracks, 3)
assert "r0_bigvehicle_500" in tracks and "r0_bigvehicle_501" in tracks, "large vehicle track was not split at its gap"
ka.extend_heads(tracks, 2)
ka.extend_tails(tracks, 3)
assert all(v for v in tracks.values()), "a track disappeared"
assert tracks["r0_face_3"][0][0] == 0, "lead buffer did not reach frame 0"
opts = ka.Options(thin_pct=4.0, interpolation="linear")
assert opts.linear_kf
print("post-processing chain ok:", {k: (v[0][0], v[-1][0]) for k, v in tracks.items()})

# 3. a vehicle front taken for a face must not be reported as a face (faces on a vehicle: small and in its upper part)
import numpy as np


class FakeFaceDetector:
    def __init__(self, rows):
        self.rows = rows

    def setInputSize(self, size):
        pass

    def detect(self, img):
        return None, np.array(self.rows, dtype=np.float32)


def face_row(x, y, w, h, score=0.9):
    return [x, y, w, h] + [0] * 10 + [score]


det = mod.PrivacyDetector(False, False, 0.65, 0.2, 640, "cpu", region="vehicles", carface_max_pct=35)    # no model download here
det.carfaces = True
frame = np.full((1080, 1920, 3), 90, np.uint8)
car = (7, (600, 500, 760, 610), 0.9)             # 160 x 110 px; its crop is enlarged 3x onto the canvas, origin (592, 494)
det.face = FakeFaceDetector([face_row(24, 18, 480, 330)])                 # the whole car front: as wide as the car
assert det._faces_in_vehicles(frame, [car]) == [], "a car-sized 'face' was accepted"
det.face = FakeFaceDetector([face_row(174, 48, 72, 90)])                  # 24 x 30 px, windshield height
assert len(det._faces_in_vehicles(frame, [car])) == 1, "a plausible occupant face was dropped"
det.face = FakeFaceDetector([face_row(174, 270, 72, 90)])                 # same size, but in the lower part of the vehicle
assert det._faces_in_vehicles(frame, [car]) == [], "a face in the lower part of the vehicle was accepted"
det.faces_global, det.carfaces = True, False
det.face = FakeFaceDetector([face_row(600, 500, 160, 110)])               # whole-picture search: same car front
assert [o for o in det.detect(frame, [car], 0) if o[0] == "face"] == [], "a car front was reported as a face"
assert len([o for o in det.detect(frame, [], 1) if o[0] == "face"]) == 1, "without vehicles a face must be kept"
det.faces_global = True
det.face = FakeFaceDetector([face_row(652, 525, 14, 63)])                 # a thin vertical sliver, not a face
assert [o for o in det.detect(frame, [], 2) if o[0] == "face"] == [], "a thin sliver was reported as a face"
print("faces on vehicles: plausibility ok")
vehicle = (600, 500, 780, 645)                                            # 180 x 145, as in the car-sized false alarm
assert not det._plate_fits_vehicle((600, 500, 781, 645), vehicle, 1920, 1080), "a car-sized 'plate' was accepted"
assert not det._plate_fits_vehicle((610, 520, 750, 600), vehicle, 1920, 1080), "a 'plate' covering most of the car was accepted"
assert det._plate_fits_vehicle((660, 590, 715, 604), vehicle, 1920, 1080), "a normal plate was dropped"
assert det._plate_fits_vehicle((0, 700, 114, 748), (0, 640, 170, 900), 1920, 1080), "a plate on a car cut off by the border was dropped"
print("plates on vehicles: plausibility ok")

# 4. finding the source videos: next to the project file, in sub-folders, in an explicit media folder
import shutil
import tempfile
base = tempfile.mkdtemp()
try:
    stub = type("P", (), {})()
    stub.path = os.path.join(base, "project.kdenlive")
    stub.media_root = ""                      # Kdenlive wrote no folder: relative names used to be looked up in the working directory
    stub._find_below = mod.KdenliveProject._find_below.__get__(stub)
    locate = lambda raw, media=None: mod.KdenliveProject.locate(stub, raw, media)
    for rel in ("same.mp4", "clips/sub.mp4", "a/b/deep.mp4", "a/b/c/too_deep.mp4"):
        os.makedirs(os.path.dirname(os.path.join(base, rel)), exist_ok=True)
        open(os.path.join(base, rel), "w").close()
    assert locate("same.mp4") == os.path.join(base, "same.mp4")
    assert locate("/old/place/sub.mp4") == os.path.join(base, "clips", "sub.mp4")
    assert locate("deep.mp4") == os.path.join(base, "a", "b", "deep.mp4")
    assert not os.path.exists(locate("too_deep.mp4"))
    other = tempfile.mkdtemp()
    open(os.path.join(other, "elsewhere.mp4"), "w").close()
    assert locate("elsewhere.mp4", other) == os.path.join(other, "elsewhere.mp4")
    shutil.rmtree(other)
    print("source video search ok")
finally:
    shutil.rmtree(base)

# 5. frames are numbered by time stamp: a missing frame in the file must not shift the numbers that follow
class FakeCapture:
    """A video whose frames 3 and 7 are missing; time stamps (and frame pictures) are those of the original positions."""
    def __init__(self):
        self.frames = [n for n in range(20) if n not in (3, 7)]
        self.pos = 0

    def set(self, prop, value):
        self.pos = int(value)

    def grab(self):
        ok = self.pos < len(self.frames)
        self.pos += 1
        return ok

    def read(self):
        ok = self.grab()
        return ok, (self.frames[self.pos - 1] if ok else None)

    def get(self, prop):
        return self.frames[self.pos - 1] * 1001.0 / 30.0


for start in (0, 2, 12):
    reader = mod._TimedReader(FakeCapture(), 30000 / 1001)
    reader.seek(start)
    seen = []
    while True:
        ok, picture, number = reader.read()
        if not ok:
            break
        assert picture == number, "frame %d was numbered %d" % (picture, number)
        seen.append(number)
    assert seen == [n for n in range(start, 20) if n not in (3, 7)], (start, seen)
print("frame numbering by time stamp ok")

# 6. tools/sync_check.py carries its own copy of the video reader: it must be the same code
check = open(os.path.join(ROOT, "tools", "sync_check.py"), encoding="utf-8").read()
reader = src[src.index("class _TimedReader"):src.index("class _VehicleRoiMemory")].rstrip()
assert reader in check, "tools/sync_check.py has an outdated copy of _TimedReader"
print("sync_check reader up to date")

# 7. time strings: the tool must read them as MLT does, and write positions that MLT cannot misread
proj = type("P", (), {})()
proj.fps = 30000 / 1001


def mlt_frames(text):
    """MLT's own conversion (mlt_property.c): plain number = frames, clock = floor(hours) + floor(minutes) + rounded seconds."""
    if ":" not in text:
        return int(text)
    h, m, sec = text.split(":")
    return int(mod.math.floor(proj.fps * int(h) * 3600) + mod.math.floor(proj.fps * int(m) * 60) + round(proj.fps * float(sec)))


for f in (0, 1, 175, 1300, 16825, 21359, 107892, 323999):
    written = mod.KdenliveProject.frame_to_tc(proj, f)
    assert mlt_frames(written) == f, "frame %d written as %s is read by MLT as %d" % (f, written, mlt_frames(written))
for text in ("00:09:21.336", "00:04:00.000", "01:02:03.500", "16825"):
    assert mod.KdenliveProject.parse_time(proj, text) == mlt_frames(text), text
print("time strings match MLT")
print("Smoke test passed.")
