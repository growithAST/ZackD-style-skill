# Prompt 2 · Make a new Short: storyboard first, then an editable Blender project

**Used for:** the worked example `examples/chili-not-hot/` (Claude Code + Blender, 2026-11-25).
Needs an agent that can run Blender with Python (`blender --background --python …`) or a Blender MCP
connection. Without one, the agent should hand you the `bpy` script to run yourself.

Fill in the **[brackets]**. The original chili prompt is below the template.

## Template

```
Create a cinematic 3D explainer Short — visual storyboard and Blender project.
You are an expert 3D animator, Blender artist, cinematic storyteller and scientific visualisation artist.
First read and follow the skill `real3d-explainer-shorts` (SKILL.md, references/STYLE_BIBLE.md, references/BUILD_ROUTES.md).

1. Concept: Title: [TITLE]. A [15/30]-second short that explains [TOPIC]. It needs: a surprising visual hook,
   a cinematic journey inside [SUBJECT], a dramatic "BUT…" card flip, a scientific reveal of [MECHANISM],
   a satisfying payoff, and an ending that loops back to the opening. One continuous camera journey.
2. Specs: 1080x1920, 9:16, [30/60] fps, [N] frames, Blender 4.x or newer. Photoreal game-engine CGI,
   macro photography look, realistic materials, the skill's colours and lighting.
3. Audio: [SFX only, no voice-over | voice-over lines in LANGUAGE]. SFX: impacts, rumbles, whooshes,
   metallic card-flip, electrical pulses, a final impact.
4. Storyboard first: render one real still per key moment (5 stills, 9:16) from the Blender scene and,
   for each, give shot number + time, what is in frame, camera position/direction/lens, camera move,
   object animation, transition into the next shot, SFX, and the 3D text on screen. Wait for my OK.
5. Camera and animation plan: start/end camera positions, focal length, speed, lighting changes, timing,
   transitions, handles at both ends. As few cuts as possible; use the skill's camera numbers.
6. Blender project (bpy): procedural models and materials, clearly named collections, physical 3D text,
   the BUT card, camera and object animation, SFX as sequencer strips, motion blur, depth of field.
7. Do NOT render the full animation. Stills for the storyboard are fine. Save the editable .blend and
   give me instructions to render it myself.
8. Science must be correct; visual metaphors (glows, fire) must not claim things that are false.
9. Deliverables: 5 storyboard stills, the shot-by-shot table, SFX timing, the full bpy script, the .blend,
   render instructions. Never claim a file exists unless it does.
Order: read the skill → storyboard stills → plan → build in Blender → save .blend → render instructions.
```

## Original prompt used for the chili example (lists shortened, channel name removed)

```
Create a Cinematic 3D Explainer Short — Visual Storyboard and Blender Project
You are an expert 3D animator, Blender artist, cinematic storyteller, and scientific visualization artist.
I have already created a custom Claude skill named `/real3d-explainer-shorts`.
First, read and follow my existing `/real3d-explainer-shorts` skill. Use its visual style, storytelling structure, camera movement techniques, animation workflow, and Blender production guidelines.
I want to create a cinematic 3D explainer short in this style.
IMPORTANT: I do not want you to render the complete animation. I will render it myself in Blender.
Your job is to create a detailed visual storyboard with images showing how the video will look, plan the complete animation, and prepare the Blender project so I can render it later.
1. Video concept
Title: Why Does a Chili Feel Hot Without Being Hot?
Create a visually engaging 15-second cinematic 3D explainer short that explains why chili peppers create a burning sensation even though they are not physically hot.
The video should have: a surprising visual hook; a cinematic journey inside a chili pepper; a dramatic "BUT..." card flip; a scientific reveal involving capsaicin and TRPV1 receptors; a satisfying final payoff; a seamless ending that connects back to the opening.
The entire video should feel like one continuous camera journey.
2. Technical specifications: 15 seconds; 1080 × 1920; 9:16 vertical; 60 FPS; 900 frames; Blender 4.x or compatible; photorealistic 3D CGI, cinematic macro photography, realistic materials, dramatic lighting, smooth camera movements.
3. Audio requirements: NO VOICEOVER. NO NARRATION. NO DIALOGUE. Cinematic sound effects only (impacts, deep rumbles, smooth whooshes, molecular movement sounds, metallic card-flip sounds, electrical pulses, scientific activation sounds, a satisfying final impact). The story must be communicated through visuals, physical 3D text, animation and sound effects.
4. Visual storyboard — create five storyboard images, one per major shot: vertical 9:16, cinematic, consistent grading, exact framing, lighting and subject placement. For each: shot number and timestamp, the image, what is visible, camera position and direction, camera movement, object animation, transition into the next shot, sound effects, physical 3D text. If you cannot make images, give image-generation prompts. Do not render the complete animation.
5. Sound effects: a deep impact when the signal reaches the brain, a bright electrical pulse, a satisfying final cinematic impact.
6. Complete camera and animation plan per shot: start and end camera position, rotation and direction, focal length, movement and speed, object movement, lighting changes, timing, transition, extra frames at both ends. Few cuts; use the skill's camera techniques; explain how the five shots connect into one continuous journey.
7. Blender project creation (after the storyboard is approved) with Python/bpy: chili model, thermometer, capsaicin molecules, physical 3D "BUT..." card, TRPV1 receptor, nerve cell and electrical signal, brain, physical 3D text, materials and lighting, camera and object animation, transitions, sound effects. Procedural modelling and materials where possible; modular, editable, clearly named collections and objects.
8. Rendering setup: 1080 × 1920, 60 FPS, 900 frames, high-quality lighting, smooth interpolation, motion blur, depth of field, a suitable engine. Do not render the complete animation. Save the editable .blend.
9. Scientific accuracy: capsaicin activates TRPV1 receptors (heat and pain detectors), which triggers nerve signals the brain reads as burning. The chili does not need to be hot. Do not show capsaicin as fire; orange heat effects are visual metaphors.
10. Deliverables: five storyboard images; shot-by-shot storyboard with timestamps; camera and transition descriptions; the animation plan; SFX timing; the complete Blender Python script; the editable .blend; instructions to render it myself. Do not claim a file exists unless it actually exists.
11. Order: read the skill; create the five storyboard images; present the storyboard and plan; build the scene with Python; save the .blend; give render instructions.
```
