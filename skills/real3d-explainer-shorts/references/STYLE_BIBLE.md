# Real-3D Explainer Shorts: style bible (measured)

Measured 2026-11-25 from 20 of the most-viewed realistic-3D explainer Shorts (105M to 255M views
each; list in `REFERENCE_LIST.md`, numbered #01 to #20). 18 are 3D (the "core" set); #03 and #09 are
live-action explainers and only count for the caption rules. Every number below comes from the pixels
(scripts in `../scripts`, raw data in `data/`) or from frame-by-frame eye checks, and says which.
Picture rules only; sound was not analysed. The reference videos and frames are **not** in this repo
(copyright): download them yourself for study if you want to re-measure.

Copy the **craft**, never the **identity**: no channel name or logo on props (the reference channel puts
its logo on shirts, shields, cars and boats), none of its recurring characters, titles or scripts, no
clips of its videos. Your props carry nothing or your own mark.

---

## 1. Format

| Rule | Value | Source |
|---|---|---|
| Frame | 1080 x 1920, 9:16, 29.97 fps (one clip 30.00) | ffprobe, 19 of 20 |
| Length | median 30.4 s; p10 25.9 s; p90 35.8 s; range 23.4 to 45.5 s | ffprobe |
| Target length | 26 to 36 s | from the above |
| Opening | the subject is on screen and moving from frame 0. No title card, no logo sting | 0.5 s grids, 20/20 |
| Ending | last 1 to 3 s pulls back to human scale: the opening subject or person again, or a reaction (about 12 of 18, eye count from grids); 1 of 18 fades to white (4 f); no end card | grids |

## 2. Pacing: few cuts, constant change

The look is **one flying camera**. Scene changes hide inside camera moves; there are few real cuts.

| Rule | Value | Source |
|---|---|---|
| Joins (any scene change) per video | median 3; p25 1.25; p75 5; p90 8.3; mean 3.6 | eye-verified table, 18 core |
| Joins per 10 s | 1.15 average (max 3.1, #19) | same |
| One single take, no join at all | 3 of 18 videos (#01 31.0 s, #08 29.7 s, #20 29.0 s) | same |
| Segment length between joins | p10 0.64 s, p25 2.0 s, **median 4.1 s**, p75 8.2 s, p90 19.3 s | same |
| Longest take per video | median 17 s | same |
| New visual beat inside a take (new object, action, reveal, x-ray, colour highlight) | every **2.3 to 2.8 s** (median 2.6 s) | eye count on the one-take videos #01, #08, #20 |
| Caption change | every 0.6 to 0.8 s (~13 per 10 s) | captions.py |
| Camera never stops | only 14 % of 1-second windows are near still (< 60 px/s, < 3 %/s zoom, < 1.5 deg/s roll) | 887 windows |

Rule of thumb: **beat every 2.6 s, join every ~4 to 8 s, cut almost never.** Faster hard-cut
cutting (median 1.9 s) appears in only one video (#19, a dark car-trunk story) and is the exception.

## 3. Transitions (eye-verified, 18 core videos, 65 joins + 1 end fade)

| Type | Count | Share | Length (frames at 29.97) | How it looks |
|---|---|---|---|---|
| **Whip** | 24 | 37 % | 4 to 10, **median 6** | camera whips (pan, tilt or push) so fast the frame smears; scene changes inside the 2 to 3 sharpest-blur frames. Peak-blur frame sharpness < 35 % of the shot's median |
| **Hard cut** | 15 | 23 % | 1 | 8 of them in #19 (the one fast-cut video); 2 are water-surface cuts (#06); 2 stock-footage cuts (#13) |
| **Dissolve** | 10 | 15 % | 8 to 12, **median 10** | straight cross-fade while **both** shots keep moving |
| **3D card flip** | 9 | 14 % | **always 10** | see 3.1 |
| Flash white-out | 3 | 5 % | 8 to 12 | explosion / energy flash fills frame white (or purple), new scene under it |
| Dust / cloud / splash fills frame | 4 | 6 % | 6 to 10 | dust cloud, white cloud or water splash covers the lens, then reveals the new place |
| Slide panel | 1 (live-action #03) | | 8 | dark panel slides up from the bottom |

**Whip vs fast move (counting rule):** a whip is a join only if the subject or place is different on the two
sides of >= 2 smeared frames (#05 649 archer -> another man = join). A fast move that lands on the same
subject is a camera move, not a join (#10 601 soldier pull-back).

In-place changes are **not joins** (count them as beats): x-ray ghosting (body fades to 50 %
transparent showing vessels/bones, 10 to 12 f), material swap (chain mail dissolves into plate armour
in 10 f while the camera moves), time-lapse relight (#16: 12 day/night relights in 3.2 s, ~8 f each,
camera locked), cut-away window opening in skin (#08), object recolour highlight.

### 3.1 The card flip (signature move)
- Used on the **pivot word** of the script ("But…", "And not only…", "This triggers…"):
  5 of 9 flips land on "But…", 2 more on a contrast line; 2 flip into an ending or footage.
- Placement: **17 to 30 % of runtime** (5 to 11 s) in 5 of 9 cases, 1 at 50 %, 3 late (77 to 95 %)
  as a final reveal.
- Geometry (frames, #02 145 to 157 and #05 182 to 195): the whole picture is a flat card that rotates
  about its vertical centre axis. Out-half 5 f (0 to 90 deg, ease-in), in-half 5 f (90 to 0 deg,
  ease-out), total 10 f. Background behind the card pure black #000000, black columns peak at
  91 % of frame width at edge-on. Strong perspective (near edge grows, far edge shrinks), horizontal
  motion blur on the card. The caption stays flat and unrotated on top.

## 4. Camera

All numbers: 1-second windows inside takes, 18 core videos, joins excluded, at 1080 px width; pan is
the shift of the frame **centre** (so a push-in alone reads ~0 px/s; checked on a synthetic centred zoom:
3.5 px/s, 11.8 %/s). Real noise floor, measured on the locked camera of the #16 time-lapse
(frames 470 to 560): 26 px/s, 3.8 %/s, 3.0 deg/s. Values under that are "still".

| Rule | p10 | p25 | median | p75 | p90 |
|---|---|---|---|---|---|
| Image translation (pan / tilt / track) px/s | 10 | 24 | **65** | 196 | 486 |
| Zoom (push-in or pull-out) % per second | 1.0 | 3.4 | **10.8** | 36 | 95 |
| Roll deg/s | 0.1 | 0.4 | 1.4 | 4.9 | 15 |

- **The move is mostly a push or pull, not a pan:** 67 % of seconds zoom >= 5 %/s, only 31 % translate
  >= 150 px/s; 23 % of seconds are a pure push/pull (zoom >= 5 %/s with pan < 60 px/s). Roll >= 3 deg/s in 36 %.
- Per video, median zoom ranges 2.7 %/s (#11 dental, slow) to 41 %/s (#15 sword, frantic); median pan
  16 px/s (#02) to 338 px/s (#06).
- Push-in and pull-out are balanced (frames pushing 42 %, pulling 38 %, per-frame sign).
- Typical arc of a take: start wide or mid, **push in** toward the detail (often through skin, a
  cut-away window or into a mouth), hold the macro while things happen, **pull out** back to the wide at
  the end (#01: push 0 to 15 s, pull 25 to 31 s; #08 same).
- Macro and very low angles are normal: lens is close to surfaces, foreground objects pass the lens.
- Fast orbit or whip pans between subjects instead of cuts (#07 frames 58 to 80: bullets orbit, no cut).
- Shallow depth of field almost always: background and near foreground are soft bokeh (eye estimate
  from all 0.5 s grids; not measured).
- Motion blur: heavy blur only on whips (1.3 % of all frames are "very blurred", < 45 % median sharpness).

## 5. Look: light, colour, materials

### 5.1 Grading (palette.py, frame stats, 18 core)
| Rule | Value |
|---|---|
| Mean lightness L* | median 57 (range 27 dark trunk to 76 white studio) |
| Shadows L* p5 | median ~22: blacks are lifted, almost nothing is crushed (pixels <= 5: 0.1 to 1 %) |
| Highlights L* p95 | median ~84; clipped pixels (>= 250) 0.3 to 2 % (specular only; 6 % on white studio) |
| Saturation (HSV mean) | median 0.43 (0.19 snow to 0.80 dark blue) |
| Contrast (grey std) | 44 to 73 |

### 5.2 Backdrops (sampled from edge columns at y = 100 / 500 / 900 px)
- **Sky-blue studio gradient** (no horizon, or a far horizon), in 9 of 18:
  deep `#0B9BF0` (top) to `#37AEF9` to `#42B7FD` (lower); lighter variant `#509DFD` to `#91C3F6` to `#A2CBF4`;
  pale `#65C0FF` to `#A6DBFF`. Floor under it: green grass `#497D1B` or a light ground.
- **White studio** `#FAFAFA` to `#FDFDFD` seamless (bee, dental): 2 of 18.
- Real locations: desert, snow (high key, sat 0.19), underwater teal `#3580A2` / `#33E9F4`, forest, dark
  car trunk lit deep blue `#031D45` / `#083773`.

### 5.3 Accent colours (pixel-sampled)
| Use | Colour |
|---|---|
| Pain / impact glow, soft radial + 2 to 3 thin ripple rings | `#E55956` core, `#D53E3E` edge |
| Inflammation / heat | `#E64D3D`, `#EF6858` |
| Blood, arteries | `#C5091C`, fresh `#FC3F01` |
| Veins (stylised) | `#0640A4` |
| "Look here" recolour highlight on the key object: green | `#3BE400` (bright `#6EFD0D`) |
| … yellow | `#FFEB4B` (also `#D99E0A` on tissue) |
| … cyan-blue | `#5FADE8` |
| Energy / magic | purple `#A24CF2`, green tunnel `#3CE604` |
| 3D arrow | pure red `#F40000` |
| Pus / particles | glowing yellow-green spheres |

### 5.4 Materials and light (eye check of full-res stills)
- Game-engine realism, not photoreal film: clean PBR assets, slightly glossy.
- Skin: pores and fine hair normal maps, warm `#DAA491` / `#BE856D`, soft subsurface feel.
- Anatomy is simplified medical-illustration: saturated red muscle, wet specular highlights, blue veins,
  yellow fat; cut-away surfaces are clean.
- Metal: brushed, soft environment reflections. Wood, bark, cloth: high-detail texture.
- Key light soft and bright, outdoor sun gives defined shadows (desert, field); studio shots have soft
  contact shadows. Ambient is high (lifted shadows, 5.1).

## 6. Graphics inside the scene (no flat 2D overlays except captions)
- **Recolour highlight:** the object being talked about turns a flat bright colour (5.3) and stays while it is
  discussed: ~2 s (#15 green sword 8.5 to 10.5 s), ~2.5 s (#14 yellow uvula 1.5 to 4.0 s), ~7 s (#12 yellow blade 6.5 to 14 s); n = 3, eye from grids.
- **Pain glow:** red radial glow on the body part, pulses about every 0.4 s (n = 1: #05 on 664 / off 676 to 680 / on 682).
- **3D arrows** in the scene, red, pointing at the action (#15), or simple grey arrows (live action).
- **X-ray / ghost:** skin or clothes fade to ~50 % to show the inside.
- **Cut-away window:** an oval hole opens in skin to show the layers (#08).
- **Warning label** "DO NOT ATTEMPT" when a risky act is on screen: heavy italic sans, all caps, white,
  black outline ~3 px, cap height 55 px, box x 225 to 854 (centred), y 194 to 249; on for ~46 % of #12.
- **2D diagram inserts** are rare (1 video): flat tan skin with a brown outline line.

## 7. Captions (captions.py on 20 videos; timing from the 10 videos with coverage >= 0.9)
| Rule | Value |
|---|---|
| Font | **Tahoma Bold, 74 px** (overlay matches: width 590 vs 592 px measured, x-height 41 px) |
| Case | sentence case as spoken, lower case except the first word of a sentence and names |
| Colour | white `#FFFFFF` fill, black outline 2 to 4 px (dark pixels sit p50 1.9 px / p90 3.8 px from the glyph edge), soft dark shadow (`#323136`) about 3 px down-right (pixel samples + eye) |
| Position | one line, centred x = 539/540; ascender top y = 1470, **baseline y = 1526**, descender 1540 (79.5 % of height) |
| Width | median 440 px, max ~980 px (never wraps) |
| Words per caption | 1 to 4, mean 2.4 (eye count, n = 20 captions of #05) |
| On screen | median 0.6 to 0.8 s each (p10 0.2 s, p90 1.1 to 1.3 s), ~13 captions per 10 s |
| Coverage | captions on 90 to 98 % of runtime; hard switch, no animation |
| Exception | #01 has no captions at all (full-res scan of the caption band, every 5th frame: max 96 caption-like px vs ~10 000 for a caption) |

## 8. Faces and reactions
- Faces appear in 10 of 18 videos; 8 have none (pure object / anatomy stories).
- In videos with people: a face is readable ~30 to 55 % of the time (eye estimate from the 0.5 s grids,
  n = 10 videos; the eye-confirmed Haar detector gives a lower bound of 10 to 18 %, `data/faces.json`).
- Face size: median face height 7 to 20 % of frame height; biggest close-up 46 % (#18 opener).
- Characters: generic stock-looking adults, calm "presenter" pose (arms down, A-pose stance #04),
  plain tee and jeans or a costume for the period.
- Expressions: neutral-curious most of the time; pain scream (mouth wide, eyes squeezed); worry with
  hand on face; open-mouth surprise; relieved smile at the end.
- Reaction timing (n = 1 event, #05 frames 664 to 706): impact -> mouth starts to open **0.55 s (16 f)** later ->
  full scream 10 f after that -> held >= 1 s while the glow pulses. Treat as a guide, not a law.

## 8b. Scene kinds (eye count from the 0.5 s grids; number of core videos out of 18)
| Scene kind | Videos | Examples |
|---|---|---|
| Full-figure person in a studio or outdoor set (presenter or victim) | 9 | #04, #05, #07, #10, #15, #16, #17, #18, #19 |
| Body-part macro on skin (leg, finger, arm, face, mouth) | 6 | #01, #02, #08, #13, #14, #20 |
| Cross-section / cut-away of tissue | 6 | #01, #02, #08, #11, #14, #20 |
| POV hands (viewer's own hands do the action) | 5 | #07, #10, #12, #15, #19 |
| Mechanism close-up (machine, tool, latch) | 4 | #12, #15, #16, #19 |
| Historical period set | 3 | #07, #10, #18 |
| Size comparison against a known thing / scale jump (field, park, map, globe) | 2 | #04, #06 |
| Underwater | 2 | #06, #17 |
| X-ray / ghost body | 2 | #04 (+ #08 cut-away window) |
| In-place time-lapse (healing, day/night) | 2 | #01, #16 |
| Miniature metaphor (tiny boxer inside the mouth) | 1 | #14 |
| VFX spectacle (explosion, energy, portal) | 1 | #15 |
| Stock live footage inserted (do **not** copy this) | 2 | #13, #14 |

## 9. Story shape seen in the pictures
1. Frame 0: the situation already happening (subject + action).
2. 2 to 6 s: push in to the detail.
3. 5 to 11 s: pivot ("But…") with a card flip into the inside / alternative.
4. Middle: macro process, one beat per ~2.6 s, highlights and glows.
5. Last 2 to 4 s: pull back out to the human-scale result.

## 10. Checklist for a new video (numbers to hit)
- [ ] 26 to 36 s, 1080 x 1920, 29.97 fps.
- [ ] 0 to 5 joins in total (median 3), segments ~4 s median; at least one take >= 8 s.
- [ ] A new visual beat every 2 to 3 s inside takes.
- [ ] Camera moving in >= 79 % of seconds; mostly push/pull: median ~11 %/s zoom, ~65 px/s pan, roll ~1.4 deg/s.
- [ ] Joins: whips 6 f, dissolves 10 f, one card flip of exactly 10 f on the "But" line at 17 to 30 %.
- [ ] Captions: Tahoma Bold 74 px, white + 3 px black outline + 3 to 4 px shadow, baseline y 1526, centred,
      1 to 4 words, 0.6 to 0.8 s each.
- [ ] Light, lifted shadows (L* p5 ~ 15 to 35), mean L* 42 to 66, saturation 0.24 to 0.62.
- [ ] Key object recolour highlight or pain glow from 5.3; no flat UI graphics.
- [ ] Nothing that names or shows the reference channel.
- [ ] `scripts/score_render.py` shows no FAIL (16 of 18 references pass with no FAIL; the 2 that fail are #01, no captions, and #06, captions under-read on a bright backdrop).

## 11. Measurement notes and limits
- Auto detector vs eye table (core 18): precision 0.60, recall 0.85; misses were 6 whips, 3 dissolves,
  1 hard cut. That is why every join in `data/transitions_verified.csv` was checked by eye with
  every-frame strips (`missscan.py`), not taken from the detector.
- Camera numbers come from a similarity transform on tracked corners at 180 x 320 (centre shift); parallax-heavy or
  very blurred frames are excluded (inliers < 0.15).
- The miss-scan (`missscan.py`) looks for blur dips, tracking loss and change peaks; it does **not** flag
  slow dissolves (#05 325 and #19 576 were found by eye on the 0.5 s grids). Every strip was re-read at full size.
- Scorer ranges (`score_render.py`) are what the scorer itself reads on the 18 references (p10 to p90 = target,
  min to max = ok), saved in `data/scorer_reference_values.json`; its join count is raw detector output.
- Not measured (eye only): depth of field, words per caption beyond one video, story shape.
- Face detector (Haar + eye check) is precise but misses CG faces in dark or blue light; face share is
  given as an eye estimate plus the detector lower bound.
- Caption detection fails on white or bright backdrops (#06, #10 to #12 coverage 0.53 to 0.76); timing
  rules use only videos with coverage >= 0.9.
