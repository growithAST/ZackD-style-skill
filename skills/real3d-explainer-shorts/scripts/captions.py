#!/usr/bin/env python3
"""Measure burned-in captions: white glyphs with a dark edge in the lower-middle band.

For every 2nd frame: mask = near-white pixels (min channel > 228) that touch a dark pixel
(the outline/shadow) within 3 px. Text box = bounding box of the largest row cluster.
Caption events = runs of frames with a stable mask. Outputs per video:
  centre y / height / width (px at 1080x1920), x-height (cap height of lowercase),
  words per caption from the source title is not available, so we report caption
  on-screen time and width; plus the shadow offset estimated from dark pixels.
Usage: captions.py VIDEO [...] --out DIR
"""
import argparse, json
from pathlib import Path
import numpy as np
import re as _re
import cv2


def vid_id(p):
    """Output folder name: leading number of 'NN - title.mp4', else a safe slug of the file name."""
    st = Path(p).stem
    m = _re.match(r'^(\d{1,3})\s*-', st)
    return m.group(1) if m else _re.sub(r'[^A-Za-z0-9_-]+', '_', st)[:48]


def text_mask(bgr):
    h, w = bgr.shape[:2]
    y0, y1 = int(h * 0.45), int(h * 0.92)
    band = bgr[y0:y1, int(w * 0.04):int(w * 0.96)]
    white = (band.min(axis=2) > 228)
    dark = (band.max(axis=2) < 70).astype(np.uint8)
    near_dark = cv2.dilate(dark, np.ones((7, 7), np.uint8)) > 0
    m = (white & near_dark).astype(np.uint8)
    return m, y0, int(w * 0.04)


def box(m):
    rows = m.sum(1)
    if rows.max() < 6:
        return None
    # cluster rows with text
    on = rows > 3
    best, cur = None, None
    for i, v in enumerate(on):
        if v:
            cur = [i, i] if cur is None else [cur[0], i]
        elif cur is not None and i - cur[1] > 6:
            if best is None or rows[cur[0]:cur[1] + 1].sum() > rows[best[0]:best[1] + 1].sum():
                best = cur
            cur = None
    if cur is not None and (best is None or rows[cur[0]:cur[1] + 1].sum() > rows[best[0]:best[1] + 1].sum()):
        best = cur
    if best is None or best[1] - best[0] < 25 or best[1] - best[0] > 140:
        return None
    sub = m[best[0]:best[1] + 1]
    cols = np.where(sub.sum(0) > 0)[0]
    if len(cols) < 40:
        return None
    return best[0], best[1], cols[0], cols[-1], int(sub.sum())


def run(path, outdir):
    cap = cv2.VideoCapture(str(path)); fps = cap.get(cv2.CAP_PROP_FPS) or 30
    i, recs = 0, []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        if i % 2 == 0:
            if f.shape[1] != 1080:
                f = cv2.resize(f, (1080, 1920))
            m, y0, x0 = text_mask(f)
            b = box(m)
            if b:
                t, btm, l, r, px = b
                recs.append(dict(i=i, top=t + y0, bottom=btm + y0, left=l + x0, right=r + x0, px=px,
                                 sig=cv2.resize(m[t:btm + 1, l:r + 1].astype(np.float32), (64, 12)).ravel().tolist()))
            else:
                recs.append(dict(i=i))
        i += 1
    n = i
    # caption events: consecutive frames with similar signature
    ev, cur = [], None
    for r in recs:
        if 'top' not in r:
            if cur: ev.append(cur); cur = None
            continue
        s = np.array(r['sig'])
        if cur and abs(r['right'] - r['left'] - cur['w']) < 25 and np.abs(s - cur['sig']).mean() < 0.18:
            cur['end'] = r['i']; cur['tops'].append(r['top']); cur['bots'].append(r['bottom'])
        else:
            if cur: ev.append(cur)
            cur = dict(start=r['i'], end=r['i'], w=r['right'] - r['left'], cx=(r['left'] + r['right']) / 2,
                       sig=s, tops=[r['top']], bots=[r['bottom']])
    if cur: ev.append(cur)
    ev = [e for e in ev if e['end'] - e['start'] >= 4]
    durs = np.array([(e['end'] - e['start'] + 2) / fps for e in ev])
    tops = np.array([np.median(e['tops']) for e in ev]); bots = np.array([np.median(e['bots']) for e in ev])
    ws = np.array([e['w'] for e in ev]); cxs = np.array([e['cx'] for e in ev])
    cover = sum(e['end'] - e['start'] + 2 for e in ev) / n
    res = dict(video=Path(path).name, captions=len(ev), coverage=round(cover, 3),
               dur_median=round(float(np.median(durs)), 2) if len(ev) else None,
               dur_p10=round(float(np.percentile(durs, 10)), 2) if len(ev) else None,
               dur_p90=round(float(np.percentile(durs, 90)), 2) if len(ev) else None,
               top_med=int(np.median(tops)) if len(ev) else None, bottom_med=int(np.median(bots)) if len(ev) else None,
               box_h_med=int(np.median(bots - tops)) if len(ev) else None,
               centre_y_med=int(np.median((tops + bots) / 2)) if len(ev) else None,
               centre_x_med=int(np.median(cxs)) if len(ev) else None,
               width_med=int(np.median(ws)) if len(ev) else None, width_max=int(ws.max()) if len(ev) else None,
               per_10s=round(10 * len(ev) / (n / fps), 2))
    od = Path(outdir) / vid_id(path); od.mkdir(parents=True, exist_ok=True)
    json.dump(res, open(od / 'captions.json', 'w'), indent=1)
    return res


if __name__ == '__main__':
    from multiprocessing import Pool
    ap = argparse.ArgumentParser(); ap.add_argument('videos', nargs='+'); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    with Pool(7) as p:
        for r in p.starmap(run, [(v, a.out) for v in a.videos]):
            print(json.dumps(r))
