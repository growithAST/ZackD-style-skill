# Build routes: how to make each rule in practice

All routes are free except the AI video generators (they use the tool's own credits). Pick one route for
the 3D, then do captions and joins either inside it or in a compositor (HyperFrames, Remotion, ffmpeg,
DaVinci Resolve, CapCut…). Numbers in brackets point to `STYLE_BIBLE.md`.

## Route A: Blender with Python (`bpy`) — best realism (worked example: `examples/chili-not-hot/`)
- **Run a build script:** `blender --background --python build_scene.py` (Mac: `/Applications/Blender.app/Contents/MacOS/Blender`, Windows: `"C:\Program Files\Blender Foundation\Blender 4.x\blender.exe"`). The script resets the scene, builds procedural models and materials, keys the camera and saves a `.blend`.
- **Output:** 1080x1920. 29.97 fps (bible §1) or 60 fps for smoother motion; at 60 fps double every frame count in the bible (a whip = 12 f, flip = 20 f).
- **Engine:** EEVEE for speed (bloom, motion blur, depth of field on); Cycles for best skin and glass.
- **Backdrop [5.2]:** world shader = radial or vertical gradient `#0B9BF0` (top/edges) → `#42B7FD` (centre/lower). Light the objects with a separate soft neutral-cool ambient so reds stay red (blue world light turns red objects pink).
- **Grade [5.1]:** Filmic/AgX, exposure so mean L* is ~57 and the darkest 5 % sits near L* 15–35 (no crushed blacks).
- **Camera [4]:** one camera keyed along the whole film. Default move = slow push-in (~10 %/s: animate focal length or dolly), small roll drift (~1.4 deg/s), pans ~65 px/s. Push into the detail, hold the macro, pull back to human scale at the end. 28–50 mm, f/2.8–f/5.6 depth of field on the subject.
- **Card flip [3.1]:** parent a thin card (or a plane with the rendered frame) to the camera; out-half 0→90° about its vertical axis in 5 f @30 (ease-in), hide the cut behind it, in-half 90→0° (or two black panels parting) in 5 f, pure black world behind. Add a metallic whoosh.
- **Whip [3]:** keyframe a fast pan/tilt over 6 f with heavy motion blur (shutter 0.5–1.0); swap the scene on the middle (most-blurred) frame.
- **Dissolve [3]:** render both shots with the camera still moving and cross-fade 10 f in the compositor or sequencer.
- **In-scene graphics [6]:** recolour highlight = swap the object's material to flat emission `#3BE400` / `#FFEB4B` / `#5FADE8`; pain glow = emissive sphere/ring `#E55956` pulsing every ~0.4 s; arrows = extruded red `#F40000` meshes; x-ray = animate skin alpha to ~0.5.
- **Text:** 3D text objects parented to the camera on the caption line (baseline y 1526 of 1920), or add 2D captions later.
- **Sound:** add SFX as sequencer strips so the `.blend` renders a finished MP4 (H.264 + AAC).

## Route B: three.js (code, headless capture)
- Scene in a web page; capture frames with Puppeteer/Playwright (step the clock frame by frame) then join with ffmpeg: `ffmpeg -framerate 30 -i f_%05d.png -c:v libx264 -pix_fmt yuv420p out.mp4`.
- Use `MeshPhysicalMaterial` (clearcoat for wet tissue, transmission for glass), an HDRI or a gradient background, `PMREMGenerator` for reflections, and a post-processing bokeh pass for depth of field.
- Strong for objects, anatomy, machines and macro; realistic human faces are weak, so keep faces small or stylised.

## Route C: HTML video tools (HyperFrames, Remotion) or ffmpeg — captions, joins, assembly
- **Caption [7]:** `font: bold 74px Tahoma; color:#fff; -webkit-text-stroke: 3px #000; paint-order: stroke fill; text-shadow: 3px 3px 2px rgba(50,49,54,.85);` centred, baseline at y 1526, one line, 1–4 words, hard switch every 0.6–0.8 s. (Tahoma ships with Windows and macOS; on Linux use a metric-compatible substitute such as DejaVu Sans Bold and check the width.)
- **Card flip:** CSS `perspective: 1200px` on a black stage, the frame as a card, `rotateY(0→90deg)` over 5 frames ease-in, swap, `rotateY(-90→0deg)` over 5 frames ease-out, horizontal blur during the turn.
- **Whip:** translate the frame fast plus a directional blur (ffmpeg `gblur` with `sigmaV` low, or a canvas motion blur) for 6 frames, cut on the middle frame.
- **Dissolve:** 10-frame opacity cross-fade (ffmpeg `xfade=transition=fade:duration=0.33`).

## Route D: AI video generators (Google Flow / Veo, Kling, Runway, Sora, Pika…)
- One clip per beat group; start each clip from the last frame of the previous one so the camera "flies on".
- Put the bible's numbers into every prompt: "photoreal game-engine CGI, sky-blue seamless studio gradient #0B9BF0 to #42B7FD, soft key light, lifted shadows, shallow depth of field, continuous slow push-in, no cuts, no text, no logos, 9:16".
- Generate without text; add captions, the card flip and whips in Route C.
- A full ready-to-paste prompt pack: `prompts/06_ai_video_tool_prompt.md`.

## Check the result
`python scripts/score_render.py final.mp4` grades duration, joins, camera, captions and colour against
the ranges measured on the references (16 of 18 references pass with no FAIL).
