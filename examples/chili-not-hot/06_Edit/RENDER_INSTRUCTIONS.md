# R20 · How to render it yourself

Everything is already set up in `06_Edit/blender/R20_chili.blend`: EEVEE, 1080×1920, 60 fps, frames 1–900 (15 s), 64 samples, motion blur, depth of field, bloom, 18 sound strips, MP4 output.
Made and checked in **Blender 5.3**. Open it in 5.3 (older versions may drop the compositor bloom or some settings).

Keep the folder layout as it is: the sounds are linked relatively (`//../../05_Audio/sfx/…`), so the .blend must stay in `06_Edit/blender/` next to `05_Audio/`.

## 1 · Look at it first (no render)
1. Open `R20_chili.blend`.
2. Viewport: Material Preview or Rendered (Z menu). Look through the camera: Numpad 0.
3. Press Space in the timeline to play. Sound plays in sync (sync is set to "Sync to Audio"). Expect EEVEE to play slower than real time in Rendered view; that's normal.
4. Want to hear the sound timing at full speed? Play `06_Edit/storyboard/R20_sfx_animatic.mp4` (stills + the same SFX).

## 2 · Quick test render (a few minutes)
1. Output Properties → Resolution % = 50. Render Properties → Sampling → Render = 16.
2. Output Properties → Frame Start/End: e.g. 290–360 (the BUT flip) or 770–810 (the flash + loop).
3. Render → Render Animation (Mac: Cmd/Ctrl F12 · Windows: Ctrl F12). It writes `07_Export/R20_chili_v1.mp4` (change the name in Output Properties if you want to keep tests separate).
4. **Put 100 % and 64 samples back before the final.**

## 3 · Final render

### Option A: straight to MP4 (simplest)
- Render → Render Animation (Mac: Cmd/Ctrl F12 · Windows: Ctrl F12). Output: `07_Export/R20_chili_v1.mp4`, H.264 + AAC with all SFX mixed in.
- Time here: about 13 s per frame → **~3.3 hours** for 900 frames. Keep the computer awake and plugged in.
- Downside: if it stops halfway, the MP4 is lost and you start again.

### Option B: PNG frames, then join (safer for a long render)
1. Output Properties → File Format: **PNG** (RGB, 8-bit). Output path: `//../../07_Export/frames/R20_####.png`.
2. Render Animation. If it stops, set Frame Start to the next missing frame and render again; finished frames stay.
3. Join frames + sound (run in the `R20_Chili_Not_Hot` folder):

```bash
ffmpeg -framerate 60 -i 07_Export/frames/R20_%04d.png -i 05_Audio/sfx/SFX_mix_preview.wav -c:v libx264 -pix_fmt yuv420p -crf 16 -preset slow -c:a aac -b:a 256k -shortest 07_Export/R20_chili_v1.mp4
```

`SFX_mix_preview.wav` is the same 18 sounds at the same frames as the Blender strips (made by `05_Audio/sfx/make_sfx.py`). To use Blender's own mix instead: Render → Render Audio… → WAV, and use that file.

## 4 · Loudness (optional)
The SFX mix measures **−18 LUFS, peak −1.3 dBFS**. YouTube Shorts and Reels play quieter mixes as they are (they don't boost them). To make it −14 LUFS like most Shorts:

```bash
ffmpeg -i 07_Export/R20_chili_v1.mp4 -c:v copy -af loudnorm=I=-14:TP=-1:LRA=11 -c:a aac -b:a 256k 07_Export/R20_chili_v1_loud.mp4
```

## 5 · After the render
Put the MP4 in `07_Export/` and check it with `python skills/real3d-explainer-shorts/scripts/score_render.py` before upload.

## If something looks wrong
- **No sound in the MP4:** check that Output Properties → Encoding → Audio Codec is AAC and the 18 `SFX_…` strips show in the Video Sequencer (they turn red if a file is missing: the folder was moved).
- **Black frames:** the sound strips don't replace the picture (checked). If you add any *image/video* strip to the sequencer, Blender will render the sequencer instead of the 3D scene.
- **Too slow:** Render Properties → Raytracing off, or Sampling 32. Motion blur adds time; keep it, it hides the two camera jumps.
- **Rebuild from scratch** (e.g. after changing timings in the `T` table): run the script headless, never inside an open session with unsaved work:

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_r20_chili.py -- --out R20_chili.blend
```

Run it inside `06_Edit/blender/`. Then rerun `make_sfx.py` if you moved any sound cue (keep its `PLACE` list in step with the script's `SFX` list).
