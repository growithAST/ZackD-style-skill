---
name: real3d-explainer-shorts
description: Measured style bible + tools for realistic-3D "how it works / what happens if / inside your body" explainer Shorts (9:16, ~30 s). One flying camera, few hidden joins (whips 6 f, dissolves 10 f, a 10-frame card flip on the "But" line), a new visual beat every ~2.6 s, Tahoma Bold captions at baseline y 1526, sky-blue studio, recolour highlights and pain glows. Use when someone wants such a Short planned, storyboarded, built (Blender, three.js, HTML video tools or AI video generators), reviewed or scored against the measured numbers, or wants to measure new reference Shorts.
---

# Realistic-3D explainer Shorts (measured style)

Everything here was measured frame by frame from 20 of the most-viewed realistic-3D explainer Shorts
(105M–255M views each) on 2026-11-25. **Read `references/STYLE_BIBLE.md` before planning:** every rule
there has a number and says where it came from. `references/REFERENCE_LIST.md` maps #01–#20 to titles.

**Genre, not identity.** Never put the reference channel's name or logo on props, never reuse its
characters, titles, scripts or clips, and never present your video as theirs.

## The style in 10 lines
1. 26–36 s, 1080x1920, 29.97 fps, subject already moving at frame 0. No title card.
2. One flying camera: median 3 scene joins per video; 3 of 18 videos have none.
3. Inside takes, a new beat (reveal, x-ray, highlight, action) every ~2.6 s; captions change every ~0.7 s.
4. The camera never rests and mostly pushes/pulls: median 10.8 %/s zoom, 65 px/s pan, 1.4 deg/s roll; only 14 % of seconds near still.
5. Joins: whip 6 f (37 %), hard cut (23 %), dissolve 10 f while both shots move (15 %), card flip 10 f (14 %), flash/dust/cloud/splash filling the frame (11 %).
6. Card flip on the pivot line ("But…"), usually at 17–30 % of runtime; pure black #000 behind the card.
7. Sky-blue studio gradient #0B9BF0 → #42B7FD (or white #FAFAFA), lifted shadows, mean L* ~57, saturation ~0.43.
8. Game-engine realism: clean PBR, wet glossy simplified anatomy (red muscle, blue veins), shallow depth of field.
9. Graphics live inside the scene: flat recolour highlight (#3BE400 / #FFEB4B / #5FADE8), red pain glow #E55956 with ripple rings, red 3D arrows, x-ray ghosting, skin cut-away window.
10. Captions: Tahoma Bold 74 px, white, 2–4 px black outline, ~3 px down-right shadow, centred, baseline y 1526, 1–4 words.

## Workflow for a new video
1. **Ask first, in one message:** topic, length (default 30 s), language, voice-over or SFX only, captions yes/no, build route (below), whether the user renders it themself.
2. **Script:** a pain/question first line, a "But…" pivot, a payoff, a short recap or call to action. Check every fact.
3. **Beat sheet** before any 3D: one row per ~2.6 s beat with time, caption chunks (1–4 words), camera move (with the bible's numbers), in-scene graphic and join type. Mark the "But" pivot → card flip. Check it against bible §10.
4. **Storyboard with real frames:** render or draw one still per key moment (5–6 stills) and show them before building the full animation. Wait for the user's OK.
5. **Build** with one of the routes in `references/BUILD_ROUTES.md`:
   - **Blender (`bpy`)**: best realism, free. A complete worked example lives in the repo at `examples/chili-not-hot/` (procedural scene, camera path, card flip, 3D text, SFX strips).
   - **three.js** (headless frame capture) for objects, anatomy and machines.
   - **HTML video tools** (HyperFrames, Remotion) or ffmpeg for captions, joins and assembly.
   - **AI video generators** (Google Flow/Veo, Kling, Runway, Sora…) with prompts that state the bible's camera, colours and lighting (repo: `prompts/06_ai_video_tool_prompt.md`).
6. **Match the reference by pixels** (optional, for a close match): put each of your stills next to the closest reference frame, measure colours from full-size pixels, list differences, fix one shot at a time, check every join on frame strips (repo: `prompts/03_match_reference_by_pixels.md`).
7. **Score the render:** `python scripts/score_render.py RENDER.mp4` → fix any FAIL, look at WARNs.

## Tools (`scripts/`, Python 3.9+, macOS / Windows / Linux)
Install once: `pip install -r requirements.txt` (OpenCV, NumPy, scikit-learn, Pillow). `ffmpeg` on PATH is
needed only for the helper commands in the docs. The repo's `setup/` scripts make a virtual environment.

| Script | What it does |
|---|---|
| `analyze.py VIDEOS… --out DIR` | per-frame colour, sharpness, camera motion (pan/zoom/roll), change score; candidate joins (hard/whip/flip/relight/check); shots |
| `contact.py grid\|frames\|cuts\|cands\|peaks …` | contact sheets for eye checks (0.5 s grids, every-frame strips, one row per candidate) |
| `missscan.py` | every-frame strips at blur dips / tracking loss / change peaks not yet in a verified table (finds joins hidden in whips) |
| `captions.py VIDEOS… --out DIR` | caption box position, size, on-screen time, coverage |
| `palette.py VIDEOS… --out DIR` | k-means palette, backdrop colour, L*/saturation stats, swatch strips |
| `dtest.py` | dissolve probe (experimental; false hits on smooth moves, verify by eye) |
| `score_render.py VIDEO [--out DIR]` | runs the three analysers and grades the video against the bible's ranges |

Detector honesty: precision 0.60 / recall 0.85 against eye labels. Treat its joins as candidates;
confirm with `contact.py cands` and `missscan.py` sheets before counting.

## Measuring more reference videos
Name files `NN - title.mp4`. Then `analyze.py` → `contact.py grid` (look at all of it) → `contact.py cands`
(label each candidate by eye) → `missscan.py` (look for hidden joins) → add rows to
`references/data/transitions_verified.csv` → `captions.py`, `palette.py` → update the bible's numbers
(repo: `prompts/01_study_reference_shorts.md`).

## Files
- `references/STYLE_BIBLE.md`: all rules with numbers and sources.
- `references/BUILD_ROUTES.md`: how to build each rule in Blender, three.js, HTML tools or AI video tools.
- `references/REFERENCE_LIST.md`: the 20 measured Shorts (#01–#20).
- `references/data/`: verified transitions, camera/pacing/face stats, detector accuracy, scorer reference values, per-video CSV/JSON.
- `requirements.txt`: Python packages for the scripts.
