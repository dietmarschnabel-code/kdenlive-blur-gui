#!/usr/bin/env python3
"""Which picture is "frame N"?  Compares the tool's way of reading a video with ffmpeg (and melt, Kdenlive's engine).

    python3 tools/sync_check.py VIDEO SECONDS            e.g.  python3 tools/sync_check.py GX037701.MP4 561.4
    python3 tools/sync_check.py VIDEO SECONDS --from-start     also read the whole file up to that point (slow)

SECONDS is the position inside the VIDEO FILE (clip time), not the timeline time. Needs ffmpeg, ffprobe, OpenCV.
The picture should move at that position (a passing car, the camera riding), otherwise frames cannot be told apart."""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

import cv2
import numpy as np

FPS = 30000 / 1001.0
W, H = 480, 270


def small(img):
    return cv2.cvtColor(cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32)


def reference_frames(video, first, last, from_start=False):
    """The pictures first..last, decoded ONE AFTER THE OTHER from well before (or from the very beginning), numbered by
    time stamp. Jumping straight to a frame is not reliable for HEVC: near key frames it can deliver a later picture."""
    reader = _TimedReader(cv2.VideoCapture(video, cv2.CAP_FFMPEG), FPS)
    reader.seek(0 if from_start else max(0, first - 150))
    refs = {}
    while True:
        ok, frame, number = reader.read()
        if not ok or number > last:
            return refs
        if number >= first:
            refs[number] = small(frame)


def ffmpeg_frame(video, n):
    t = max(0.0, (n - 0.5) / FPS)
    out = subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.6f" % t, "-i", video, "-frames:v", "1", "-vf", "scale=%d:%d" % (W, H),
                          "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    return small(np.frombuffer(out, np.uint8).reshape(H, W, 3)) if len(out) == W * H * 3 else None


def melt_frame(video, n, tmp):
    target = os.path.join(tmp, "melt_%d.png" % n)
    subprocess.run(["melt", "-profile", "atsc_1080p_2997", video, "in=%d" % n, "out=%d" % n,
                    "-consumer", "avformat:" + target], capture_output=True, timeout=600)
    img = cv2.imread(target)
    return None if img is None else small(img)


def best_match(picture, refs):
    """-> (frame number of the most similar reference, difference, difference of the second best)"""
    diffs = sorted((float(np.mean(np.abs(picture - r))), n) for n, r in refs.items() if r is not None)
    return diffs[0][1], diffs[0][0], diffs[1][0] if len(diffs) > 1 else 999.0


# the video reader of the tool (same code as in kdenlive_blur_gui.py 1.5.3 and newer), so this check runs on its own
class _TimedReader:
    """Reads a video and numbers every frame the way Kdenlive does: by its TIME STAMP on the project's frame rate.

    Counting the decoded frames (or seeking by frame number) is wrong as soon as a file has a missing frame - cameras
    drop frames from time to time. From that point on every box would be written one frame early (two after the second
    gap...), i.e. it would run ahead of the car in Kdenlive. Frames that fall on an already used number (a source with a
    higher frame rate than the project) are skipped."""
    def __init__(self, cap, fps):
        self.cap, self.fps = cap, fps
        self.last, self.stamps, self.missing = -1, True, 0
        self.seen = 0                                        # highest time stamp read so far

    def _stamp(self):
        return int(round(self.cap.get(cv2.CAP_PROP_POS_MSEC) * self.fps / 1000.0))

    def seek(self, first):
        """Positions so that the next read() delivers the first frame with a number >= first."""
        self.first, self.last = first, first - 1
        target = max(0, first - 10)
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, target)
        if target == 0:
            return
        for _ in range(6):
            if not self.cap.grab():
                break
            stamp = self._stamp()
            if stamp <= 0:                                   # the file has no usable time stamps: count as before
                self.stamps = False
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, first)
                return
            if stamp < first:                                # landed before the start; read() skips the rest
                return
            target = max(0, target - (stamp - first) - 10)   # missing frames made the jump land too late: go back further
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, target)
            if target == 0:
                return

    def read(self):
        """-> (ok, frame, frame number)"""
        while True:
            ok, frame = self.cap.read()
            if not ok:
                return False, None, None
            idx = self._stamp() if self.stamps else self.last + 1
            if self.stamps and idx <= 0 and self.seen > 0:  # time stamps stopped: continue counting
                self.stamps, idx = False, self.last + 1
            self.seen = max(self.seen, idx)
            if idx <= self.last:
                continue
            if self.last >= self.first:
                self.missing += idx - self.last - 1
            self.last = idx
            return True, frame, idx


def drop_frame_timecode(n):
    """Frame number -> the timecode Kdenlive shows for 29.97 fps (drop frame, "hh:mm:ss;ff")."""
    tens, rest = divmod(n, 17982)
    n += 18 * tens + (2 * ((rest - 2) // 1798) if rest >= 2 else 0)
    return "%02d:%02d:%02d;%02d" % (n // 108000, (n // 1800) % 60, (n // 30) % 60, n % 30)


def compare_picture(video, picture_file, n, from_start):
    """Which frame of the file is the picture that was saved from Kdenlive at position n?"""
    img = cv2.imread(picture_file)
    if img is None:
        sys.exit("Cannot read the picture " + picture_file)
    refs = reference_frames(video, max(0, n - 15), n + 15, from_start)
    if n not in refs:
        sys.exit("The video could not be read at that position")
    picture = small(img)
    m, d, d2 = best_match(picture, refs)
    print("Difference of your picture to the frames around position %d (smaller = more similar):" % n)
    print("   " + "  ".join("%+d: %.2f" % (k - n, float(np.mean(np.abs(picture - refs[k])))) for k in range(n - 3, n + 4) if k in refs))
    note = "" if d2 > d * 1.15 else "   (unsure: the picture hardly moves here)"
    print("The saved picture is frame %d of the file; expected %d  ->  offset %+d%s" % (m, n, m - n, note))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("seconds", type=float)
    ap.add_argument("--from-start", action="store_true")
    ap.add_argument("--picture", help="a frame saved from Kdenlive's clip monitor at that position")
    a = ap.parse_args()
    n = int(round(a.seconds * FPS))
    if a.picture:
        compare_picture(a.video, a.picture, n, a.from_start)
        return
    print("This position in Kdenlive's clip monitor: %s  (frame %d)" % (drop_frame_timecode(n), n))

    ns = {"_TimedReader": _TimedReader}
    here = os.path.dirname(os.path.abspath(__file__))
    for folder in (here, os.path.dirname(here)):                       # only information: which tool version lies here
        script = os.path.join(folder, "kdenlive_blur_gui.py")
        if os.path.exists(script):
            text = open(script, encoding="utf-8").read()
            found = re.search(r'^__version__ = "([^"]+)"', text, re.M)
            print("Note: %s is version %s" % (script, found.group(1) if found else "unknown"))

    cap = cv2.VideoCapture(a.video, cv2.CAP_FFMPEG)
    if not cap.isOpened():
        sys.exit("Cannot open " + a.video)
    print("OpenCV %s | reported fps %.5f | reported frame count %d" % (cv2.__version__, cap.get(cv2.CAP_PROP_FPS), cap.get(cv2.CAP_PROP_FRAME_COUNT)))

    # 1. time stamps of the file (no decoding): holes before the position
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts_time", "-of", "csv=p=0", a.video],
                         capture_output=True, text=True).stdout
    pts = sorted(float(x.strip().strip(",")) for x in out.split() if x.strip().strip(",") not in ("", "N/A"))
    if pts:
        before = [p for p in pts if p - pts[0] < a.seconds]
        holes = [(q - pts[0], int(round((q - p) * FPS)) - 1) for p, q in zip(before, before[1:]) if q - p > 1.5 / FPS]
        print("File: first time stamp %.4f s | frames stored before %.2f s: %d, expected about %d | holes: %d %s"
              % (pts[0], a.seconds, len(before), n, len(holes), ["at %.2f s (%d frame)" % h for h in holes[:8]]))

    # 2. reference pictures
    refs = reference_frames(a.video, max(0, n - 6), n + 6, a.from_start)
    if not refs:
        sys.exit("The video could not be read at that position")

    def report(title, picture, label=n):
        if picture is None:
            print("  %-46s no picture" % title)
            return
        m, d, d2 = best_match(picture, refs)
        note = "" if d2 > d * 1.15 else "   (unsure: the picture hardly moves here)"
        print("  %-46s shows frame %d -> offset %+d%s" % (title, m, m - label, note))

    print("\nWhich picture is frame %d (%.3f s)?  offset 0 = same as decoding one frame after the other" % (n, n / FPS))
    report("ffmpeg, jump to the time", ffmpeg_frame(a.video, n))
    cap.set(cv2.CAP_PROP_POS_FRAMES, n)
    ok, fr = cap.read()
    report("OpenCV, jump by frame number (up to 1.5.2)", small(fr) if ok else None)

    for title, back in (("tool 1.5.3, range starts here", 0), ("tool 1.5.3, range starts 600 frames earlier", 600),
                        ("tool 1.5.3, range starts at the beginning", n if a.from_start else None)):
        if back is None:
            continue
        reader = ns["_TimedReader"](cv2.VideoCapture(a.video, cv2.CAP_FFMPEG), FPS)
        reader.seek(max(0, n - back))
        while True:
            ok, fr, number = reader.read()
            if not ok or number >= n:
                break
        report(title, small(fr) if ok else None, number if ok else n)
        print("      (time stamps usable: %s, missing frames seen: %d)" % (reader.stamps, reader.missing))

    if shutil.which("melt"):
        with tempfile.TemporaryDirectory() as tmp:
            report("melt (the engine of Kdenlive)", melt_frame(a.video, n, tmp))
    else:
        print("  melt not found - if Kdenlive is an AppImage/Flatpak, run this where its 'melt' is on the PATH")


if __name__ == "__main__":
    main()
