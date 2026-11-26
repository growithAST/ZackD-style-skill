# Example: "Why does a chili feel hot without being hot?" (15 s, Blender)

Made with the `real3d-explainer-shorts` skill using `prompts/02_make_video_storyboard_blender.md`,
then refined with `prompts/03_match_reference_by_pixels.md`.

| File | What it is |
|---|---|
| `07_Export/chili_not_hot_9x16.mp4` | the finished 9:16 Short (voice-over + SFX) |
| `06_Edit/STORYBOARD.md` | shot-by-shot plan: camera, timing, transitions, SFX, 3D text |
| `06_Edit/storyboard/` | storyboard stills rendered from the Blender scene + SFX animatic |
| `06_Edit/COMPARE.md` | differences found against the reference look and how they were fixed |
| `06_Edit/blender/build_r20_chili.py` | procedural Blender build script (models, materials, camera, BUT card flip, text, SFX strips) |
| `06_Edit/blender/R20_chili.blend` | the editable Blender project (made in Blender 5.3) |
| `06_Edit/RENDER_INSTRUCTIONS.md` | how to preview and render it yourself |
| `06_Edit/VOICEOVER.md` | voice-over lines timed to the video (Roman Hinglish) |
| `05_Audio/sfx/` | 16 synthesized SFX + full mix; `make_sfx.py` regenerates them (needs `scipy`) |

Keep the folder layout: the `.blend` links the sounds by relative path (`//../../05_Audio/sfx/`).
Rebuild the scene from scratch: see the run line at the top of `build_r20_chili.py` (macOS, Windows, Linux).

**Score (`score_render.py`):** colour, brightness, camera zoom, stillness and joins PASS. Duration FAILs
on purpose (the brief asked for 15 s; the style median is 30 s), and the caption checks FAIL because this
Short uses short camera-locked 3D labels instead of word-by-word captions. Use it as a Blender/camera/look
example, not as a caption example.
