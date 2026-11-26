# R20 vs reference frames · difference list (round 1, 2026-11-25)

Reference frames are study-only and not included in this repo.
Pairs (closest reference frame per key moment, full-size 1080x1920 pixels):

| Key moment | Ours | Closest reference |
|---|---|---|
| 1 hook: hero object in studio | f12 | #02 f60 (finger + splinter, blue studio) |
| 2 inside: macro + glowing particles | f250 | #02 f480 (skin cross-section, glowing yellow pus) |
| 3 BUT flip | f336 | #02 f150 (card flip, edge-on) |
| 4 receptor macro | f470 | #08 f300 (glossy vessels on sky blue) |
| 4b nerve fly-along | f580 | #08 f150 (vein tube + needle on sky blue) |
| 5 brain + pain glow | f712 | #04 f420 (red vessel body on sky blue) |

Measured (L* mean / p5 / p95, HSV sat, grey std = contrast, corner colours):

| | L* | p5 | p95 | sat | contrast | corners (TL/TR/BL/BR) |
|---|---|---|---|---|---|---|
| ours f12 | 63.6 | 41.2 | 81.8 | 0.47 | 47.1 | #087DB0 #087DB0 #B8CCDB #B6CADA |
| ref #02 f60 | 60.5 | 47.8 | 65.8 | 0.64 | 21.4 | #0073A4 ×4 |
| ours f250 | 53.0 | 26.1 | 79.0 | 0.72 | 41.2 | #D1725C #D55F3E #C64B26 #D4694B |
| ref #02 f480 | 56.9 | 22.8 | 92.9 | 0.73 | 48.3 | #1989C2 #178AC2 #C17616 #1E0902 |
| ours f336 | 41.2 | 10.5 | 86.0 | 0.46 | 54.1 | #8C2C37 #D7D7D7 #765B53 #D6D7D7 |
| ref #02 f150 | 20.0 | 0.0 | 65.0 | 0.23 | 69.5 | #000000 ×4 (62 % pure black) |
| ours f470 | 45.8 | 29.7 | 61.1 | 0.63 | 30.5 | #8C2C37 #862833 #C88066 #9E6A59 |
| ref #08 f300 | 47.8 | 14.8 | 84.3 | 0.74 | 61.4 | #00347F #26A8D9 #E5AF91 #D97D6E |
| ours f580 | 35.7 | 24.6 | 81.7 | 0.66 | 46.4 | #872934 #731A27 #6F1624 #761C29 |
| ref #08 f150 | 54.4 | 16.5 | 84.3 | 0.66 | 62.2 | #E6C1AD #03A2D4 #E5BCA5 #B42503 |
| ours f712 | 45.8 | 27.0 | 81.9 | 0.55 | 52.2 | #872833 #791E2B #741A27 #7B1F2C |
| ref #04 f420 | 69.9 | 33.5 | 80.1 | 0.67 | 38.0 | #00A5FB ×4 |

## Differences

### Everywhere
1. **Backdrop.** References keep the seamless sky-blue studio even in anatomy shots (#02, #04, #08); corners are one flat blue (#0073A4 or #00A5FB), lighter toward the centre (#3F91C8 / #49BEFF). Ours switches to a dark maroon dome (#87–8C 28–2C 33–37) from f317 on.
2. **No floor / horizon.** Reference hero objects float in seamless blue. Ours has a white floor + horizon (bottom corners #B8CCDB).
3. **Colour handling.** Reference saturation 0.64–0.74; ours 0.46–0.66 (AgX Punchy desaturates, pure #00A5FB blue is unreachable).
4. **Labels.** Reference words: white, Tahoma Bold, cap ~53 px, centred, baseline y 1526, median width 440 px. Ours: up to 3× bigger, at the top of frame, some yellow.
5. **Glow.** Reference emissive particles have bloom halos (clipped cores, 18.6 % clipped pixels in #02 f480). Ours have no bloom (0.81 %).
6. **Object count.** File has 244 objects: 87 inside the chili, 104 in the nerve set (60 floating backdrop cells), 14 text. Reference hook = 2 objects on an empty backdrop; anatomy shots = a few large readable forms.

### Shot 1 (f12 vs #02 f60)
7. Framing: reference = one hero object, upright, centred, entering from the bottom edge, camera at its height, straight on. Ours: diagonal chili, cut off on the right, small, thermometer + big title compete.
8. Contrast 47 vs 21: reference lighting is soft and flat (p5 47.8), ours has a hard floor/backdrop split.

### Shot 2 (f250 vs #02 f480)
9. Reference shows a **cut-away cross-section seen from outside**, blue sky still visible at the top, layers readable. Ours is a tunnel inside the chili (no blue anywhere).
10. Particles: reference bright glowing yellow with halos; ours pale yellow molecules, no glow.
11. Flesh colour: reference reds #EC6653 / #D6573E, pinks #FEA09A; ours washed salmon #D68D7E / #F2BDB2.

### Shot 3 (f336 vs #02 f150)
12. Reference flip: the picture is a card turning edge-on over **pure black** (62 % of pixels #000). Ours: card flips away over the receptor scene, no black.

### Shot 4 (f470 / f580 vs #08 f300 / f150)
13. Backdrop maroon vs sky blue (see 1).
14. Materials: reference = saturated glossy anatomy (deep blue #0640A4-ish, pure red), textured tissue; ours = toy-like violet/green blobs on a grey-brown membrane; nerve pale cream on maroon.
15. Contrast 30 vs 61: ours is flat and dim (p95 61 vs 84).

### Shot 5 (f712 vs #04 f420)
16. Backdrop maroon vs blue (L* 46 vs 70).
17. Brain pale pink with weak glow; reference forms are saturated red on blue.

Intentional differences (kept from the brief, not bugs): physical 3D text instead of flat captions; a physical BUT card; SFX only; 15 s / 60 fps.

---

# Round 2 (after fixes) · same reference frames, full-size pixels

Comparison sheets contain reference frames, so they are not included in this repo.

| | L* | p5 | p95 | sat | contrast | corners |
|---|---|---|---|---|---|---|
| ours f12 | 65.5 | 44.0 | 71.9 | 0.78 | 22.8 | #009CF0 ×4 |
| ref #02 f60 | 60.5 | 47.8 | 65.8 | 0.64 | 21.4 | #0073A4 ×4 |
| ours f250 | 56.3 | 34.0 | 97.4 | 0.61 | 49.4 | #0D9CF0 #039CF0 #029CF0 #972A28 |
| ref #02 f480 | 56.9 | 22.8 | 92.9 | 0.73 | 48.3 | #1989C2 #178AC2 #C17616 #1E0902 |
| ours f334 | 12.2 | 0.0 | 74.4 | 0.06 | 61.6 | #000000 ×4 (78 % black) |
| ref #02 f150 | 20.0 | 0.0 | 65.0 | 0.23 | 69.5 | #000000 ×4 (62 % black) |
| ours f470 | 56.3 | 29.9 | 84.4 | 0.66 | 35.4 | #009CF0 #039DF1 #FF6454 #C8554C |
| ref #08 f300 | 47.8 | 14.8 | 84.3 | 0.74 | 61.4 | #00347F #26A8D9 #E5AF91 #D97D6E |
| ours f580 | 61.5 | 33.8 | 97.4 | 0.63 | 34.0 | #009CF0 #009CF0 #843333 #965950 |
| ref #08 f150 | 54.4 | 16.5 | 84.3 | 0.66 | 62.2 | #E6C1AD #03A2D4 #E5BCA5 #B42503 |
| ours f712 | 60.7 | 31.1 | 87.3 | 0.59 | 41.8 | #009CF0 ×2, tissue bed below |
| ref #04 f420 | 69.9 | 33.5 | 80.1 | 0.67 | 38.0 | #00A5FB ×4 |

Labels (measured white-glyph rows, f12): ours y 1468–1524 vs reference 1470–1540 (ascender top / baseline match; the reference box goes lower only because "people" has descenders).

## Fixed in round 2
1. Seamless radial sky-blue studio in every shot (no floor, no maroon dome, 60 floating backdrop cells removed: 244 → 208 objects).
2. Standard view + bloom; objects lit by a neutral ambient so reds stay red (chili #A6505D → #C54649).
3. Labels white, caption size and position measured to the reference, camera-locked (no smear, no sinking, no reflections), each with an exit.
4. Shot 1: one upright hero object, straight-on camera; contrast 22.8 vs 21.4.
5. Shot 2: cut-away seen from outside (front half swings off) instead of a tunnel; glowing particles; flesh deep red; L* 57.7 vs 56.9.
6. Shot 3: frame-sized card turns over pure black (out-half 10 f), black panels part (in-half 10 f).
7. Shot 4: glossy deep-blue helix-bundle TRPV1, tissue tone, yellow nerve, red arteries, blue veins, streaky tissue bed; signal red-orange; pore hidden until it opens.
8. Shot 5: whole brain on blue, red pain glow + ripples (no blow-out); "Brain fooled" leaves under the flash (was riding onto the loop frame).
9. Boolean cut-away replaced by a split mesh (render back to ~13 s/frame at full size).
10. Final checks: removed two leftover tunnel lights that put a red-orange hot spot on the chili flesh (would read as heat in the chili); removed a foreground vein that crossed the lens at f495; tissue bed and vessels now run past the frame in the brain shots (no slab edge or tube ends).

How joins were checked: no shot sequences are rendered (your no-full-render rule), so every fix was checked on frame strips around its boundaries: lid exit f128–140, card f296–350 (incl. jump f316/317), flash f776–802 (jump f784/785), labels on/off, and frame 1 vs 900.

## Still different (and why)
- **Shot 4 contrast** 34–35 vs 61: the reference frame is mostly huge dark-blue vessels; ours is a receptor on a membrane. Closing it fully means filling the frame with vessels, which would hide the receptor that the story needs.
- **Saturation** 0.62–0.66 vs 0.73–0.74 in the anatomy shots: the cream placenta and pink membrane are naturally paler than glossy vessels.
- **Hook backdrop vs its paired frame (#02 f60)**: corners #009CF0 vs #0073A4, still open. Ours follows the bible and #04 (#00A5FB); #02 is a darker, greyer blue. Pick one and it is one colour change (`COL['sky_top']` / `sky_bottom`).
- **Detail density**: the reference uses detailed sculpted/textured assets (hair, fibres, skin pores). Ours are procedural; closer needs real textures or sculpted assets.
- **Traded against the brief to match the reference (your call):**
  - "Journey inside the chili" is now an outside cut-away (the reference shows insides as cut-aways seen from outside). The v1 tunnel version is kept: `blender/build_r20_chili_v1_tunnel.py`.
  - "Physical 3D text in the scene" is now 3D text locked to the camera on the caption line (reference captions are flat and steady). It is still extruded, lit 3D text, but it no longer sits in the world.
- **Intentional (brief)**: a physical BUT card instead of flipping the picture itself; 15 s / 60 fps.
