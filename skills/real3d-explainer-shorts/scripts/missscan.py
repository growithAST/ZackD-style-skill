#!/usr/bin/env python3
"""Find places a cut could hide that are NOT in the verified table, and make every-frame strips.

Signals (from analyze.py frames.csv): sharpness dip (< 0.5 x local median), tracking inliers < 0.3,
change score > 2.0. Events within 8 frames of a verified row are skipped; events closer than 10
frames to each other are merged. Each strip = 10 consecutive frames (every frame) centred on the event.
Usage: missscan.py VIDEO FRAMES.csv VERIFIED.csv VIDEO_ID OUT.jpg [--w 84]
"""
import csv, sys, argparse
import numpy as np, cv2
from pathlib import Path as _P
sys.path.insert(0, str(_P(__file__).resolve().parent))
from contact import read_frames, sheet

ap = argparse.ArgumentParser()
ap.add_argument('video'); ap.add_argument('frames'); ap.add_argument('verified'); ap.add_argument('vid'); ap.add_argument('out')
ap.add_argument('--w', type=int, default=84)
a = ap.parse_args()
rows = list(csv.DictReader(open(a.frames)))
sharp = np.array([float(r['sharp']) for r in rows]); inl = np.array([float(r['inl']) for r in rows])
score = np.array([float(r['score']) for r in rows]); n = len(rows)
med = np.array([np.median(sharp[max(0, i - 30):i + 30]) for i in range(n)])
known = [int(r['frame']) for r in csv.DictReader(open(a.verified)) if r['video'] == a.vid and r['frame']]
ev = []
for i in range(2, n - 2):
    hit = sharp[i] < 0.5 * med[i] or inl[i] < 0.3 or score[i] > 2.0
    if hit and all(abs(i - k) > 8 for k in known):
        if ev and i - ev[-1][-1] <= 10:
            ev[-1].append(i)
        else:
            ev.append([i])
centres = [int(np.median(e)) for e in ev]
idx = [c + d for c in centres for d in range(-5, 5)]
fr, _, _ = read_frames(a.video, idx, a.w)
tiles = [fr.get(i) for i in idx]
if tiles and any(t is not None for t in tiles):
    cv2.imwrite(a.out, sheet(tiles, 10), [cv2.IMWRITE_JPEG_QUALITY, 78])
print(a.vid, len(centres), centres)
