#!/usr/bin/env python3
"""Score a new render against the measured style bible (references/STYLE_BIBLE.md).

Runs analyze.py + captions.py + palette.py on the video, then checks each measured range.
Prints PASS / WARN / FAIL per rule and writes <out>/<id>/score.json.
The join count uses the automatic detector (precision 0.60, recall 0.85 against eye labels),
so a WARN on joins means: look at contact.py cands sheet before believing it.

Usage:
  python score_render.py RENDER.mp4 [--out FOLDER]   (use the venv python from setup/)
"""
import argparse, json, csv, subprocess, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
PY = sys.executable

# ranges = [hard_min, target_min, target_max, hard_max] measured on 18 reference 3D Shorts
R = dict(  # [ok_min, target_min (p10), target_max (p90), ok_max] = what THIS scorer reads on the 18 references
    duration_s=[22, 26.5, 36.5, 46],
    joins_per_10s=[0, 0, 2.4, 4.3],          # raw detector events (precision 0.60), not eye-verified joins
    longest_take_s=[7, 9.5, 31, 32],
    still_window_share=[0, 0, 0.27, 0.50],
    translate_px_s_median=[15, 26, 215, 365],
    zoom_pct_s_median=[2.5, 3.4, 31.5, 42],
    caption_coverage=[0.60, 0.66, 1.0, 1.0],  # detector under-reads on white / bright backdrops
    caption_dur_median_s=[0.25, 0.43, 0.80, 0.85],
    caption_centre_x=[530, 537, 542, 550],
    caption_top_y=[1440, 1449, 1472, 1480],
    caption_bottom_y=[1505, 1513, 1541, 1550],
    L_mean=[27, 41.5, 67.5, 77],
    L_p5=[3, 12.5, 35, 43],
    sat_mean=[0.18, 0.24, 0.63, 0.81],
)


def windows(frames_csv, skip=()):
    rows = list(csv.DictReader(open(frames_csv)))
    tx = np.array([float(r['tx']) for r in rows]); ty = np.array([float(r['ty']) for r in rows])
    sc = np.log(np.array([float(r['scale']) for r in rows])); ro = np.array([float(r['rot']) for r in rows])
    inl = np.array([float(r['inl']) for r in rows]); n = len(rows); out = []
    for s in range(1, n - 30, 15):
        if any(abs(c - s - 15) < 24 for c in skip) or inl[s:s + 30].min() < 0.15:
            continue
        out.append((np.hypot(tx[s:s + 30].sum(), ty[s:s + 30].sum()), (np.exp(abs(sc[s:s + 30].sum())) - 1) * 100, abs(ro[s:s + 30].sum())))
    return np.array(out) if out else np.zeros((1, 3))


def grade(v, r):
    if v is None:
        return 'FAIL'
    if r[1] <= v <= r[2]:
        return 'PASS'
    if r[0] <= v <= r[3]:
        return 'WARN'
    return 'FAIL'


def measure(d):
    """Scorer metrics from an analysis folder (analyze.py + captions.py + palette.py output)."""
    summ = json.load(open(d / 'summary.json')); cap = json.load(open(d / 'captions.json')); pal = json.load(open(d / 'palette.json'))
    cuts = list(csv.DictReader(open(d / 'cuts.csv'))) if (d / 'cuts.csv').stat().st_size else []
    shots = list(csv.DictReader(open(d / 'shots.csv')))
    w = windows(d / 'frames.csv', [int(c['i']) for c in cuts])
    still = float(np.mean((w[:, 0] < 60) & (w[:, 1] < 3) & (w[:, 2] < 1.5)))
    vals = dict(
        duration_s=summ['duration'],
        joins_per_10s=round(10 * len([c for c in cuts if c['kind'] != 'relight']) / summ['duration'], 2),
        longest_take_s=max(float(s['dur']) for s in shots),
        still_window_share=round(still, 3),
        translate_px_s_median=round(float(np.median(w[:, 0])), 1),
        zoom_pct_s_median=round(float(np.median(w[:, 1])), 2),
        caption_coverage=cap.get('coverage'), caption_dur_median_s=cap.get('dur_median'),
        caption_centre_x=cap.get('centre_x_med'), caption_top_y=cap.get('top_med'), caption_bottom_y=cap.get('bottom_med'),
        L_mean=pal['L_mean'], L_p5=pal['L_p5'], sat_mean=pal['sat_mean'],
    )
    return vals, cuts, summ


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('video'); ap.add_argument('--out', default=str(Path(__import__('tempfile').gettempdir()) / 'real3d_score'))
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    for s in ('analyze.py', 'captions.py', 'palette.py'):
        subprocess.run([PY, str(HERE / s), a.video, '--out', str(out)] + (['--jobs', '1'] if s == 'analyze.py' else []),
                       check=True, stdout=subprocess.DEVNULL)
    sys.path.insert(0, str(HERE)); from analyze import vid_id
    d = out / vid_id(a.video)
    vals, cuts, summ = measure(d)
    res = {k: dict(value=v, range=R[k], grade=grade(v, R[k])) for k, v in vals.items()}
    w_ = max(len(k) for k in res)
    for k, r in res.items():
        print(f"{r['grade']:4}  {k:<{w_}}  {r['value']}   target {r['range'][1]}..{r['range'][2]} (ok {r['range'][0]}..{r['range'][3]})")
    print('format', summ.get('fps'), 'fps;', 'auto joins by kind:', {k: sum(c['kind'] == k for c in cuts) for k in set(c['kind'] for c in cuts)})
    json.dump(res, open(d / 'score.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
