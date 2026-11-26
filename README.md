# Realistic-3D Explainer Shorts — a measured style skill for any AI

A ready-to-use **AI skill** for making viral realistic-3D "how it works / what happens if / inside your body"
explainer Shorts. It works in Claude (Code and Claude.ai), Google Antigravity, OpenAI Codex, Cursor,
Gemini CLI, OpenCode, or any chatbot, on macOS, Windows and Linux.

It was built by studying **20 of the most-viewed realistic-3D explainer Shorts (105M–255M views each)
frame by frame** and turning everything into numbers. Examples: how often the scene changes, how fast
the camera pushes in, the exact backdrop colours, how long a whip or a card flip lasts, and where
the captions sit, down to the pixel.

> Independent fan study of a video **genre**. Not affiliated with or endorsed by any channel. No
> reference videos, frames or logos are included. Make your own characters, props and scripts.

---

## What's inside

```
skills/real3d-explainer-shorts/     ← the skill (copy this folder into your AI tool)
├── SKILL.md                        ← short version + workflow (the AI reads this first)
├── requirements.txt
├── references/
│   ├── STYLE_BIBLE.md              ← every rule with a measured number and its source
│   ├── BUILD_ROUTES.md             ← how to build it: Blender, three.js, HTML tools, AI video tools
│   ├── REFERENCE_LIST.md           ← the 20 measured Shorts (#01–#20)
│   └── data/                       ← the analysis: verified transitions, camera, pacing, faces, per-video CSV/JSON
└── scripts/                        ← measurement + scoring tools (Python, cross-platform)
prompts/                            ← every prompt used to build and use the skill
examples/chili-not-hot/             ← a full worked example: storyboard, Blender project, SFX, final video
setup/                              ← one-click setup for macOS / Linux / Windows + skill installer
dist/real3d-explainer-shorts.zip    ← the skill zipped, for Claude.ai upload
AGENTS.md · CLAUDE.md · GEMINI.md   ← tell any AI agent opened in this repo where the skill is
```

## The style in numbers (short version)

| | Measured rule |
|---|---|
| Length | 26–36 s (median 30.4 s), 1080x1920, 29.97 fps, subject moving from frame 1 |
| Pacing | one flying camera, median **3 scene joins per video**, a new visual beat every **~2.6 s** |
| Camera | never still (only 14 % of seconds); mostly push-in/pull-out (~11 %/s), pans ~65 px/s |
| Joins | whip 6 frames (37 %), hard cut (23 %), dissolve 10 frames (15 %), **3D card flip 10 frames on "But…"** (14 %), flash/dust/splash (11 %) |
| Look | sky-blue studio `#0B9BF0 → #42B7FD`, lifted shadows, mean L* 57, game-engine PBR, shallow depth of field |
| Graphics | object turns flat green `#3BE400` / yellow `#FFEB4B` / blue `#5FADE8`; pain glow `#E55956`; red 3D arrows; x-ray |
| Captions | Tahoma Bold 74 px, white, 2–4 px black outline, centred, baseline y 1526, 1–4 words, ~0.7 s each |

Full detail with sources: [`STYLE_BIBLE.md`](skills/real3d-explainer-shorts/references/STYLE_BIBLE.md).

---

## Install

### 1. Get the files
```bash
git clone https://github.com/growithAST/ZackD-style-skill.git
```
Or click **Code → Download ZIP** on GitHub and unzip it.

### 2. Set up Python (only needed for the measuring/scoring scripts)
You need Python 3.9 or newer.
- **macOS / Linux:** `bash setup/setup_mac_linux.sh`
- **Windows:** double-click `setup\setup_windows.bat` (or run `powershell -ExecutionPolicy Bypass -File setup\setup_windows.ps1`)

This makes a `.venv` folder and installs OpenCV, NumPy, scikit-learn and Pillow. Installing `ffmpeg` is optional; you only need it for the join/convert commands in the docs.

### 3. Add the skill to your AI tool

| Tool | How |
|---|---|
| **Claude Code** (all projects) | `python setup/install_skill.py claude` → `~/.claude/skills/real3d-explainer-shorts` |
| **Claude Code** (one project) | `python setup/install_skill.py claude-project PATH/TO/PROJECT` |
| **Claude.ai / Claude Desktop** | Settings → Capabilities → Skills → upload `dist/real3d-explainer-shorts.zip` (rebuild it with `python setup/install_skill.py zip`) |
| **Google Antigravity** | all workspaces: `python setup/install_skill.py antigravity` (→ `~/.gemini/config/skills/` and the older `~/.gemini/antigravity/skills/`); one workspace: `python setup/install_skill.py agents PATH/TO/WORKSPACE` (→ `.agents/skills/`) |
| **OpenAI Codex CLI** | all projects: `python setup/install_skill.py codex` (→ `~/.codex/skills/`); one repo: `python setup/install_skill.py agents PATH/TO/REPO` |
| **Cursor, OpenCode, Gemini CLI, other agents** | open this repo as the workspace; the agent reads `AGENTS.md` / `GEMINI.md`, which points it to the skill. Or copy `skills/real3d-explainer-shorts` into your tool's skills or rules folder. |
| **Any chatbot** (ChatGPT, Gemini, Copilot…) | paste [`prompts/05_chat_only_prompt.md`](prompts/05_chat_only_prompt.md), and attach `STYLE_BIBLE.md` if the chat accepts files |

On Windows, use `py` instead of `python` if `python` is not found. Skill folder locations change between tool versions; if yours looks somewhere else, copy the folder there by hand.

---

## Use it

**Make a new Short.** Tell your AI something like:
> Use the real3d-explainer-shorts skill. Make a 30-second Short: "Why do onions make you cry?" Storyboard stills first, then build it in Blender.

The full prompt is in [`prompts/02_make_video_storyboard_blender.md`](prompts/02_make_video_storyboard_blender.md). The skill asks a few questions first. Then it writes the script and a beat sheet, shows storyboard stills, and builds the video with your chosen route:
- Blender (free, most realistic)
- three.js
- HyperFrames / Remotion / ffmpeg
- AI video tools such as Google Flow, Kling or Runway

**Check a finished video against the numbers:**
```bash
# macOS / Linux
.venv/bin/python skills/real3d-explainer-shorts/scripts/score_render.py my_short.mp4
# Windows
.venv\Scripts\python.exe skills\real3d-explainer-shorts\scripts\score_render.py my_short.mp4
```
It grades 14 things: length, joins, longest take, camera stillness, pan, zoom, caption position, size and timing, brightness, shadows and saturation. Each gets PASS / WARN / FAIL. The ranges are what the scorer reads on the 18 references; 16 of them pass with no FAIL.

**Study your own reference Shorts** (any style). Use [`prompts/01_study_reference_shorts.md`](prompts/01_study_reference_shorts.md) and the scripts:
```bash
python skills/real3d-explainer-shorts/scripts/analyze.py refs/*.mp4 --out analysis
python skills/real3d-explainer-shorts/scripts/contact.py grid "refs/01 - title.mp4" analysis/01_grid.jpg
python skills/real3d-explainer-shorts/scripts/contact.py cands "refs/01 - title.mp4" analysis/01/cuts.csv analysis/01_cands.jpg
python skills/real3d-explainer-shorts/scripts/captions.py refs/*.mp4 --out analysis
python skills/real3d-explainer-shorts/scripts/palette.py refs/*.mp4 --out analysis
```

---

## How the analysis was done (and how far to trust it)
- **Every frame of all 20 videos** was measured: colour, brightness, sharpness and camera motion. Camera motion comes from tracked corners, measured at the frame centre; the noise floor was measured on a locked shot.
- **Cuts were checked by eye, not trusted to software.** The automatic detector found 85 % of real scene changes, but only 60 % of what it flagged was real. So every candidate was labelled by hand on frame strips. A second pass hunted for cuts hidden inside whips, dust and motion blur, and found 11 more. The result is [`transitions_verified.csv`](skills/real3d-explainer-shorts/references/data/transitions_verified.csv): 65 joins.
- **Captions** were measured on the pixels. The font match was checked by laying Tahoma Bold over a real caption: 590 px rendered vs 592 px measured.
- **Colours** were sampled from full-size pixels: backdrops, highlights, pain glows.
- **Limits** are listed in bible §11. A few numbers rest on one event: reaction timing and glow pulse. Depth of field and story shape were judged by eye.

## Worked example: "Why does a chili feel hot without being hot?"
[`examples/chili-not-hot/`](examples/chili-not-hot/) contains:
- the 15-second Short made with this skill in Blender: script, storyboard stills, shot plan, and the comparison against the reference look;
- the full procedural `bpy` build script and the editable `.blend`;
- 16 synthesized SFX and an SFX animatic;
- voice-over lines, render instructions and the final MP4.

## Credits and license
Made by **Grow With AST** (YouTube: Grow With AST · Instagram: @grow_with_ast), with Claude Code, 2026-11.
`prompts/06_ai_video_tool_prompt.md` is shared under CC BY 4.0. Tahoma is a Microsoft font and is not included; it ships with Windows and macOS.
