"""
R20 - "Why does a chili feel hot without being hot?"  (S14 real-3D explainer short, v2: matched to reference frames)
Builds the whole editable Blender scene from nothing: models, materials, lights,
one flying camera, object animation, 3D text, render settings and SFX strips.

Run (headless, makes the .blend), from this folder:
  macOS:   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_r20_chili.py -- --out R20_chili.blend
  Windows: "C:\Program Files\Blender Foundation\Blender 4.2\blender.exe" -b --factory-startup -P build_r20_chili.py -- --out R20_chili.blend
  Linux:   blender -b --factory-startup -P build_r20_chili.py -- --out R20_chili.blend
Headless only: it starts from an empty file (factory reset), so do not run it inside
a Blender session that holds unsaved work. Edit the saved .blend directly instead.

1080x1920, 60 fps, frames 1-900 (15 s). EEVEE. No voice, SFX only.
Every timing lives in the T dict below; every look in the COL dict.
Science: the thermometer reads 22 C the whole time. Orange glows are metaphors that
sit only on the receptor, the nerve signal and the brain, never on the chili.
"""
import bpy, bmesh, math, os, random, sys
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
_FONT_CANDIDATES = [
    "/System/Library/Fonts/Supplemental/Tahoma Bold.ttf",          # macOS
    "C:/Windows/Fonts/tahomabd.ttf",                                 # Windows
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",          # Linux fallback
]
FONT_PATH = next((f for f in _FONT_CANDIDATES if os.path.exists(f)), "")  # "" = Blender's built-in font
SFX_DIR = os.path.normpath(os.path.join(HERE, "..", "..", "05_Audio", "sfx"))
random.seed(20)

# ---------------------------------------------------------------- timing (frames @ 60 fps)
T = dict(
    end=900,
    s1_end=150,          # shot 1 hook: chili + thermometer 22 C, push-in
    wall=152,            # cut-away fully open (front half swung away f100-136)
    caps_text=205,       # "CAPSAICIN" pops
    card_in=292,         # BUT card swings up into frame
    card_full=308,       # card fills frame
    teleport1=316,       # hidden join (camera jumps to the nerve set behind the card)
    flip_start=326,      # card flips away (20 f = 10 f @30 fps of the bible)
    flip_end=346,
    trpv1_text=350,
    dock=440,            # capsaicin docks in TRPV1
    open=446,            # channel opens, turns green
    alarm_text=458,
    pulse_start=482,     # nerve signal launches
    signal_text=540,
    pulse_brain=690,     # signal reaches the brain -> deep impact
    burning_text=700,
    fooled_text=748,
    whip_start=772,      # whip pan out of the brain
    teleport2=784,       # hidden join inside the whip
    land=800,            # final impact, "NOT HOT?" back, loop to frame 1
)

COL = dict(
    sky_top=(0x00, 0x9C, 0xF0), sky_bottom=(0x48, 0xBD, 0xFF),
    chili=(0xA8, 0x08, 0x04), flesh=(0xA8, 0x14, 0x0A), stem=(0x3E, 0x7A, 0x1E),
    pith=(0xE6, 0xCF, 0x9E), seed=(0xE3, 0xC0, 0x72), gland=(0xFF, 0x9A, 0x10),
    carbon=(0xF5, 0xDE, 0x10), oxygen=(0xE6, 0x4D, 0x3D), nitrogen=(0x5F, 0xAD, 0xE8),
    protein=(0x16, 0x3C, 0xC8), green=(0x3B, 0xE4, 0x00), orange=(0xFF, 0x8A, 0x1E),
    pain=(0xE5, 0x59, 0x56), nerve=(0xE8, 0xB0, 0x10), membrane=(0xC9, 0x78, 0x64),
    brain=(0xE0, 0x7E, 0x84), tissue_top=(0xC5, 0x48, 0x5A), tissue_bot=(0x4A, 0x0F, 0x1F),
)

def srgb(c, a=1.0):
    def lin(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (lin(c[0]), lin(c[1]), lin(c[2]), a)

# ---------------------------------------------------------------- scene reset
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.name = "R20_Chili"
    return s

scene = reset()

def coll(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or scene.collection).children.link(c)
    return c

C_RIG = coll("00_Camera_Rig")
C_STUDIO = coll("01_Studio_Set_Chili")
C_INSIDE = coll("02_Chili_Interior")
C_CARD = coll("03_BUT_Card")
C_NERVE = coll("04_Nerve_Set_TRPV1")
C_BRAIN = coll("05_Brain_Set")
C_TEXT = coll("06_3D_Text")
C_LIGHT = coll("07_Lights")

def link(obj, c):
    for uc in list(obj.users_collection):
        uc.objects.unlink(obj)
    c.objects.link(obj)
    return obj

def new_obj(name, data, c, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, data)
    c.objects.link(o)
    o.location = loc
    return o

def empty(name, c, loc=(0, 0, 0), size=0.3):
    o = bpy.data.objects.new(name, None)
    o.empty_display_size = size
    c.objects.link(o)
    o.location = loc
    return o

# ---------------------------------------------------------------- keyframe helpers
CONST_KEYS = []   # (id, data_path, frame) that must hold (teleports)

def key(idb, path, frame, value=None, index=-1):
    if value is not None:
        if index >= 0:
            getattr(idb, path)[index] = value
        else:
            setattr(idb, path, value)
    idb.keyframe_insert(path, frame=frame, index=index)

def keyv(o, path, frame, vec):
    setattr(o, path, vec)
    o.keyframe_insert(path, frame=frame)

def node_key(node_input, frame, value):
    node_input.default_value = value
    node_input.keyframe_insert("default_value", frame=frame)

def all_fcurves(idb):
    ad = getattr(idb, "animation_data", None)
    if not ad or not ad.action:
        return []
    a = ad.action
    if hasattr(a, "fcurves"):
        return list(a.fcurves)
    out = []
    for layer in a.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                out.extend(cb.fcurves)
    return out

def pop_in(o, f, scale=1.0, dur=14):
    s = scale
    keyv(o, "scale", f - 1, (0, 0, 0))
    keyv(o, "scale", f + int(dur * 0.55), (s * 1.18, s * 1.18, s * 1.18))
    keyv(o, "scale", f + dur, (s, s, s))

def pop_out(o, f, scale=1.0, dur=8):
    keyv(o, "scale", f, (scale, scale, scale))
    keyv(o, "scale", f + dur, (0, 0, 0))

def face_point(o, target):
    d = Vector(target) - Vector(o.location)
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()

# ---------------------------------------------------------------- materials
def principled(name, color, rough=0.4, metal=0.0, sss=0.0, sss_radius=(1, 0.3, 0.2),
               coat=0.0, emit=None, emit_strength=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = srgb(color)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = sss_radius
        b.inputs["Subsurface Scale"].default_value = 0.15
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.08
    if emit is not None:
        b.inputs["Emission Color"].default_value = srgb(emit)
        b.inputs["Emission Strength"].default_value = emit_strength
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    return m

def add_bump(m, scale=40.0, strength=0.25, kind="noise", distance=0.05):
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    if kind == "noise":
        tx = nt.nodes.new("ShaderNodeTexNoise")
        tx.inputs["Scale"].default_value = scale
        tx.inputs["Detail"].default_value = 6
        out = tx.outputs["Fac"]
    else:  # voronoi cells -> lipid heads / gyri
        tx = nt.nodes.new("ShaderNodeTexVoronoi")
        tx.feature = "SMOOTH_F1" if kind == "cells" else "DISTANCE_TO_EDGE"
        tx.inputs["Scale"].default_value = scale
        out = tx.outputs["Distance"]
    nt.links.new(tc.outputs["Object"], tx.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = strength
    bp.inputs["Distance"].default_value = distance
    nt.links.new(out, bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return tx

def emission_mat(name, color, strength=5.0, transparent_by_obj_alpha=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = srgb(color)
    em.inputs["Strength"].default_value = strength
    if transparent_by_obj_alpha:
        oi = nt.nodes.new("ShaderNodeObjectInfo")
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(oi.outputs["Alpha"], mix.inputs["Fac"])
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
    else:
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m

def set_mat(o, *mats):
    o.data.materials.clear()
    for m in mats:
        o.data.materials.append(m)
    return o

def smooth(o):
    for p in o.data.polygons:
        p.use_smooth = True

def subsurf(o, lv=1, rlv=2):
    md = o.modifiers.new("Subdivision", "SUBSURF")
    md.levels, md.render_levels = lv, rlv
    return md

def uv_sphere(name, c, loc, r=1.0, scale=(1, 1, 1), seg=48, rings=24):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    bm.to_mesh(me); bm.free()
    o = new_obj(name, me, c, loc)
    o.scale = scale
    smooth(o)
    return o

def cylinder(name, c, p0, p1, r, seg=24):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=d.length)
    bm.to_mesh(me); bm.free()
    o = new_obj(name, me, c, (p0 + p1) / 2)
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    smooth(o)
    return o

def rounded_box(name, c, loc, size, bevel=0.08):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(me); bm.free()
    o = new_obj(name, me, c, loc)
    o.scale = size
    md = o.modifiers.new("Bevel", "BEVEL")
    md.width = bevel; md.segments = 5; md.limit_method = "NONE"
    md.affect = "EDGES"
    o.data.update()
    return o

def curve_tube(name, c, pts, bevel, taper_pts=None, res=24):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = bevel
    cu.bevel_resolution = 8
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    sp.resolution_u = res
    o = new_obj(name, cu, c)
    if taper_pts:
        tc = bpy.data.curves.new(name + "_taper", "CURVE")
        ts = tc.splines.new("BEZIER")
        ts.bezier_points.add(len(taper_pts) - 1)
        for bp, p in zip(ts.bezier_points, taper_pts):
            bp.co = (p[0], p[1], 0)
            bp.handle_left_type = bp.handle_right_type = "AUTO"
        tob = new_obj(name + "_taper", tc, c, (0, -50, -50))
        tob.hide_render = True; tob.hide_viewport = True
        cu.taper_object = tob
    return o

# ---------------------------------------------------------------- text
FONT = bpy.data.fonts.load(FONT_PATH) if os.path.exists(FONT_PATH) else None
M_TEXT = principled("M_Text_White", (0xFF, 0xFF, 0xFF), rough=0.35, coat=0.2, emit=(0xFF, 0xFF, 0xFF), emit_strength=0.85)
M_TEXT_EDGE = principled("M_Text_Outline_Black", (0x10, 0x10, 0x12), rough=0.5)
M_TEXT_YEL = principled("M_Text_Yellow", (0xFF, 0xEB, 0x4B), rough=0.25, coat=0.5,
                        emit=(0xFF, 0xEB, 0x4B), emit_strength=0.4)

def text3d(name, body, size, loc, c=None, mat=None, outline=True, extrude=0.12):
    c = c or C_TEXT
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    if FONT:
        cu.font = FONT
    cu.size = size
    cu.extrude = extrude * size
    cu.bevel_depth = 0.012 * size
    cu.bevel_resolution = 3
    cu.align_x = "CENTER"; cu.align_y = "CENTER"
    o = new_obj(name, cu, c, loc)
    o.data.materials.append(mat or M_TEXT)
    if outline:  # black outline shell behind the face (caption look, but physical)
        cu2 = cu.copy()
        cu2.offset = 0.045 * size
        cu2.bevel_depth = 0.0
        cu2.extrude = extrude * size * 0.9
        cu2.materials.clear(); cu2.materials.append(M_TEXT_EDGE)
        o2 = new_obj(name + "_outline", cu2, c)
        o2.parent = o
        o2.location = (0.012 * size, -0.012 * size, -0.03 * size)  # down-right + behind = shadow
    return o

# ================================================================= WORLD
world = bpy.data.worlds.new("W_SkyStudio")
scene.world = world
world.use_nodes = True
wn = world.node_tree
wn.nodes.clear()
w_out = wn.nodes.new("ShaderNodeOutputWorld")
w_bg = wn.nodes.new("ShaderNodeBackground")
w_tc = wn.nodes.new("ShaderNodeTexCoord")
w_sub = wn.nodes.new("ShaderNodeVectorMath"); w_sub.operation = "SUBTRACT"; w_sub.inputs[1].default_value = (0.5, 0.5, 0)
w_mul = wn.nodes.new("ShaderNodeVectorMath"); w_mul.operation = "MULTIPLY"; w_mul.inputs[1].default_value = (0.5625, 1.0, 0)
w_len = wn.nodes.new("ShaderNodeVectorMath"); w_len.operation = "LENGTH"
w_ramp = wn.nodes.new("ShaderNodeValToRGB")
w_ramp.color_ramp.elements[0].color = srgb(COL["sky_bottom"])     # centre
w_ramp.color_ramp.elements[1].color = srgb(COL["sky_top"])        # edges / corners
w_ramp.color_ramp.elements[0].position = 0.05
w_ramp.color_ramp.elements[1].position = 0.55
wn.links.new(w_tc.outputs["Window"], w_sub.inputs[0])
wn.links.new(w_sub.outputs[0], w_mul.inputs[0]); wn.links.new(w_mul.outputs[0], w_len.inputs[0])
wn.links.new(w_len.outputs["Value"], w_ramp.inputs["Fac"])
wn.links.new(w_ramp.outputs["Color"], w_bg.inputs["Color"])
# camera sees the blue studio; objects are lit by a soft neutral-cool ambient (keeps reds red)
w_lp = wn.nodes.new("ShaderNodeLightPath")
w_amb = wn.nodes.new("ShaderNodeBackground"); w_amb.inputs["Color"].default_value = (0.62, 0.68, 0.78, 1); w_amb.inputs["Strength"].default_value = 0.55
w_mix = wn.nodes.new("ShaderNodeMixShader")
wn.links.new(w_lp.outputs["Is Camera Ray"], w_mix.inputs["Fac"])
wn.links.new(w_amb.outputs[0], w_mix.inputs[1]); wn.links.new(w_bg.outputs[0], w_mix.inputs[2])
wn.links.new(w_mix.outputs[0], w_out.inputs["Surface"])
W_STRENGTH = w_bg.inputs["Strength"]

# ================================================================= SHOT 1 - studio, chili, thermometer

# chili spine: x from -5 (stem) to +5 (tip)
CH_LEN, CH_R = 10.0, 1.0
def chili_r(t):
    shoulder = 0.62 + 0.38 * math.sin(min(t / 0.12, 1.0) * math.pi / 2)
    return CH_R * shoulder * max(0.0, 1 - t ** 1.7) ** 0.75

def chili_axis(t):
    z = CH_LEN / 2 - CH_LEN * t
    x = 0.45 * math.sin(t * 3.0) - 0.15 * t + 0.35 * t ** 3
    y = 0.0
    return Vector((x, y, z))

def build_chili():
    me = bpy.data.meshes.new("Chili")
    N_RING, N_SEG = 56, 140
    verts, faces = [], []
    for i in range(N_SEG + 1):
        t = i / N_SEG
        p = chili_axis(t)
        p2 = chili_axis(min(t + 1e-3, 1.0)); p1 = chili_axis(max(t - 1e-3, 0.0))
        tan = (p2 - p1).normalized()
        up = Vector((0, -1, 0))
        u = (up - tan * up.dot(tan)).normalized()
        v = tan.cross(u)
        r = max(chili_r(t), 0.02)
        for j in range(N_RING):
            a = 2 * math.pi * j / N_RING
            lobe = 1 + 0.06 * math.cos(3 * a + t * 2.0) + 0.012 * math.sin(17 * t + 5 * a)
            rr = r * lobe
            verts.append(p + (u * math.cos(a) + v * math.sin(a)) * rr)
    for i in range(N_SEG):
        for j in range(N_RING):
            a = i * N_RING + j; b = i * N_RING + (j + 1) % N_RING
            faces.append((a, b, b + N_RING, a + N_RING))
    # base cap (stem end)
    c0 = len(verts); verts.append(chili_axis(0.0) + Vector((0, 0, 0.05)))
    for j in range(N_RING):
        faces.append((c0, (j + 1) % N_RING, j))
    c1 = len(verts); verts.append(chili_axis(1.0) + (chili_axis(1.0) - chili_axis(0.995)).normalized() * 0.02)
    last = N_SEG * N_RING
    for j in range(N_RING):
        faces.append((c1, last + j, last + (j + 1) % N_RING))
    # split into the back half (stays) and the front half (the "lid" that swings away = cut-away)
    def is_front(face):
        js = [k % N_RING for k in face if k < (N_SEG + 1) * N_RING]
        return all(math.cos(2 * math.pi * j / N_RING) > -1e-6 for j in js)
    halves = {}
    for name, keep in (("Chili_Body", lambda f: not is_front(f)), ("Chili_Front_Lid", is_front)):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(v) for v in verts], [], [f for f in faces if keep(f)])
        me.update()
        o = new_obj(name, me, C_STUDIO)
        smooth(o)
        md = o.modifiers.new("Wall_Thickness", "SOLIDIFY")
        md.thickness = 0.07; md.offset = -1; md.material_offset = 1; md.material_offset_rim = 1
        md.use_rim = True
        subsurf(o, 1, 2)
        halves[name] = o
    global LID
    LID = halves["Chili_Front_Lid"]
    o = halves["Chili_Body"]
    skin = principled("M_Chili_Skin", COL["chili"], rough=0.28, sss=0.15, sss_radius=(1.0, 0.2, 0.1), coat=0.15)
    skin.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.35
    add_bump(skin, scale=6.0, strength=0.08)
    flesh = principled("M_Chili_Flesh_Inside", COL["flesh"], rough=0.3, sss=0.2, sss_radius=(1, 0.3, 0.15),
                       emit=COL["flesh"], emit_strength=0.05, coat=0.6)
    add_bump(flesh, scale=25.0, strength=0.15)
    set_mat(o, skin, flesh)
    set_mat(LID, skin, flesh)
    return o

chili = build_chili()
base = chili_axis(0.0)
stem_m = principled("M_Chili_Stem", COL["stem"], rough=0.45, sss=0.1)
add_bump(stem_m, scale=30, strength=0.2)
stem = curve_tube("Chili_Stem", C_STUDIO,
                  [base + Vector((0.0, 0, 0)), base + Vector((0.2, 0.05, 0.9)), base + Vector((-0.3, 0.1, 2.2)), base + Vector((0.1, 0.1, 5.0))],
                  0.16, taper_pts=[(0, 1.2), (0.3, 0.85), (1, 0.75)])
set_mat(stem, stem_m)
calyx = uv_sphere("Chili_Calyx", C_STUDIO, base + Vector((0, 0, 0.05)), r=1.0, scale=(0.72, 0.72, 0.28))
set_mat(calyx, stem_m)

# thermometer (digital probe) - reads 22 C the whole film
therm = empty("Thermometer", C_STUDIO, (0, 0, 0))
probe_in = chili_axis(0.2) + Vector((0.2, 0.1, 0))
probe_top = probe_in + Vector((2.2, -0.3, 0.9))
steel = principled("M_Probe_Steel", (0xD8, 0xDB, 0xDE), rough=0.18, metal=1.0)
plastic = principled("M_Thermo_Body", (0xF4, 0xF5, 0xF7), rough=0.35, coat=0.4)
screen_m = principled("M_Thermo_Screen", (0x06, 0x0A, 0x10), rough=0.55)
lcd_m = principled("M_Thermo_LCD", (0x7F, 0xE6, 0xFF), emit=(0x7F, 0xE6, 0xFF), emit_strength=3.0)
probe = set_mat(cylinder("Thermo_Probe", C_STUDIO, probe_in - Vector((0.6, -0.06, 0.23)), probe_top, 0.045), steel)
body = set_mat(rounded_box("Thermo_Body", C_STUDIO, probe_top + Vector((0, 0, 0.75)), (1.55, 0.42, 1.15), 0.18), plastic)
screen = set_mat(rounded_box("Thermo_Screen", C_STUDIO, probe_top + Vector((0, 0, 0.82)), (1.25, 0.46, 0.7), 0.06), screen_m)
therm_head = empty("Thermo_Head_Pivot", C_STUDIO, probe_top, 0.3)
therm_head.scale = (1.1, 1.1, 1.1)
therm_head.parent = therm
for o in (body, screen):
    o.parent = therm_head; o.location = Vector(o.location) - probe_top
probe.parent = therm
LCD_POS = probe_top + Vector((0, -0.25, 0.80))
lcd = text3d("Text_Thermo_22C", "22.0°C", 0.5, LCD_POS, c=C_STUDIO, mat=lcd_m, outline=False, extrude=0.03)
lcd.rotation_euler = (math.radians(90), 0, 0)
lcd.parent = therm_head; lcd.location = LCD_POS - probe_top
therm_head.rotation_euler = (0, 0, 0)
# face thermometer toward the hero camera direction
therm_pivot = probe_top
therm.location = (0, 0, 0)

# ================================================================= SHOT 2 - inside the chili
pith_m = principled("M_Placenta_Pith", COL["pith"], rough=0.6, sss=0.25, sss_radius=(1, 0.8, 0.5))
add_bump(pith_m, scale=35, strength=0.35, kind="cells")
seed_m = principled("M_Seed", COL["seed"], rough=0.3, sss=0.3, coat=0.4)
gland_m = principled("M_Capsaicin_Gland", COL["gland"], rough=0.08, coat=1.0, emit=COL["gland"], emit_strength=0.6)

pith_pts = [chili_axis(t) + Vector((0, 0.15, 0)) for t in (0.03, 0.12, 0.22, 0.32)]
pith = curve_tube("Placenta_Pith", C_INSIDE, pith_pts, 0.2, taper_pts=[(0, 1.0), (0.7, 0.8), (1, 0.25)])
set_mat(pith, pith_m)
for i in range(46):
    t = random.uniform(0.04, 0.28)
    a = random.uniform(0, 2 * math.pi)
    p = chili_axis(t) + Vector((math.cos(a), math.sin(a) * 0.6, 0)) * random.uniform(0.22, 0.42) + Vector((0, 0.1, 0))
    s = uv_sphere(f"Seed_{i:02d}", C_INSIDE, p, r=0.12, scale=(1, 1, 0.28), seg=20, rings=10)
    s.rotation_euler = (random.uniform(0, 3), random.uniform(0, 3), random.uniform(0, 3))
    set_mat(s, seed_m)
GLANDS = []
for i in range(30):
    t = random.uniform(0.06, 0.31)
    a = random.uniform(-0.3, math.pi + 0.3)
    p = chili_axis(t) + Vector((math.cos(a) * 0.2, 0.15 - math.sin(a) * 0.2, 0))
    g = uv_sphere(f"Capsaicin_Gland_{i:02d}", C_INSIDE, p, r=random.uniform(0.035, 0.07), seg=16, rings=8)
    set_mat(g, gland_m)
    GLANDS.append(p)

# ---------------- capsaicin molecule (real skeleton: vanillyl ring + amide + 8-methyl-non-6-enoyl chain)
ATOMS = {  # 2D layout, bond length ~1
    "r0": (1, 0, "C"), "r1": (0.5, 0.866, "C"), "r2": (-0.5, 0.866, "C"), "r3": (-1, 0, "C"),
    "r4": (-0.5, -0.866, "C"), "r5": (0.5, -0.866, "C"),
    "oh": (-2, 0, "O"), "om": (-1, 1.732, "O"), "cm": (-2, 1.732, "C"),
    "ch2": (2, 0, "C"), "n": (2.5, 0.866, "N"), "c1": (3.5, 0.866, "C"), "o1": (4.0, 1.732, "O"),
    "c2": (4.0, 0.0, "C"), "c3": (5.0, 0.0, "C"), "c4": (5.5, 0.866, "C"), "c5": (6.5, 0.866, "C"),
    "c6": (7.0, 0.0, "C"), "c7": (8.0, 0.0, "C"), "c8": (8.5, 0.866, "C"), "c9": (9.5, 0.866, "C"),
    "c10": (8.0, 1.732, "C"),
}
BONDS = [("r0", "r1", 2), ("r1", "r2", 1), ("r2", "r3", 2), ("r3", "r4", 1), ("r4", "r5", 2), ("r5", "r0", 1),
         ("r3", "oh", 1), ("r2", "om", 1), ("om", "cm", 1), ("r0", "ch2", 1), ("ch2", "n", 1), ("n", "c1", 1),
         ("c1", "o1", 2), ("c1", "c2", 1), ("c2", "c3", 1), ("c3", "c4", 1), ("c4", "c5", 1), ("c5", "c6", 1),
         ("c6", "c7", 2), ("c7", "c8", 1), ("c8", "c9", 1), ("c8", "c10", 1)]
M_ATOM = {
    "C": principled("M_Atom_C_highlight", COL["carbon"], rough=0.15, coat=1.0, emit=(0xF0, 0xF8, 0x30), emit_strength=1.2),
    "O": principled("M_Atom_O", COL["oxygen"], rough=0.15, coat=1.0, emit=COL["oxygen"], emit_strength=0.3),
    "N": principled("M_Atom_N", COL["nitrogen"], rough=0.15, coat=1.0, emit=COL["nitrogen"], emit_strength=0.3),
}
M_BOND = principled("M_Bond", (0xFF, 0xF4, 0xC8), rough=0.2, coat=0.6)

def build_capsaicin_mesh():
    me = bpy.data.meshes.new("Capsaicin")
    bm = bmesh.new()
    mats = ["C", "O", "N", "B"]
    cx = 3.75  # centre the molecule
    pos = {k: Vector((v[0] - cx, v[1] - 0.4, 0.12 * math.sin(v[0] * 1.3))) for k, v in ATOMS.items()}
    def tag(new_verts, idx):
        fs = set()
        for v in new_verts:
            fs.update(v.link_faces)
        for f in fs:
            f.material_index = idx
            f.smooth = True
    for k, (x, y, el) in ATOMS.items():
        r = 0.42 if el == "C" else 0.38
        res = bmesh.ops.create_uvsphere(bm, u_segments=18, v_segments=10, radius=r, matrix=Matrix.Translation(pos[k]))
        tag(res["verts"], mats.index(el))
    for a, b, order in BONDS:
        pa, pb = pos[a], pos[b]
        d = pb - pa
        rot = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        offs = [Vector((0, 0, 0))] if order == 1 else [Vector((0.13, 0, 0)), Vector((-0.13, 0, 0))]
        side = d.cross(Vector((0, 0, 1))).normalized()
        for off in offs:
            o = side * off.x
            m = Matrix.Translation((pa + pb) / 2 + o) @ rot
            res = bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.1, radius2=0.1, depth=d.length * 0.9, matrix=m)
            tag(res["verts"], 3)
    bm.to_mesh(me); bm.free()
    for m in (M_ATOM["C"], M_ATOM["O"], M_ATOM["N"], M_BOND):
        me.materials.append(m)
    return me

CAPS_ME = build_capsaicin_mesh()
MOLS = []
for i in range(9):
    g = GLANDS[i * 3]
    o = new_obj(f"Capsaicin_Molecule_{i:02d}", CAPS_ME, C_INSIDE, g)
    s = 0.06
    f0 = 150 + i * 9
    keyv(o, "scale", f0, (0.0, 0.0, 0.0))
    keyv(o, "scale", f0 + 14, (s, s, s))
    drift = Vector((random.uniform(-0.45, 0.45), random.uniform(-0.65, -0.3), random.uniform(-0.35, 0.25)))
    keyv(o, "location", f0, g)
    keyv(o, "location", T["teleport1"], g + drift)
    keyv(o, "rotation_euler", f0, Euler((random.uniform(0, 3), random.uniform(0, 3), random.uniform(0, 3))))
    keyv(o, "rotation_euler", T["teleport1"], Euler((random.uniform(0, 3), random.uniform(0, 3), random.uniform(0, 3))))
    keyv(o, "scale", T["teleport1"], (s, s, s)); keyv(o, "scale", T["teleport1"] + 1, (0, 0, 0))
    CONST_KEYS.append((o, T["teleport1"]))
    MOLS.append(o)

# ================================================================= SHOT 4 - nerve ending, TRPV1, ions, signal
NX0, NX1 = 99.0, 157.5
def nerve_z(x):
    k = min(max((x - 140) / (NX1 - 140), 0), 1)
    return 1.6 * (k * k * (3 - 2 * k))
NERVE_R = 1.2
nerve_pts = [Vector((x, 0, nerve_z(x))) for x in (NX0, 110, 125, 140, 150, NX1)]
nerve = curve_tube("Nerve_Fiber", C_NERVE, nerve_pts, NERVE_R, taper_pts=[(0, 1.0), (0.6, 0.85), (1, 0.6)], res=32)
nerve_tip = uv_sphere("Nerve_Ending_Tip", C_NERVE, (NX0, 0, nerve_z(NX0)), r=NERVE_R * 0.98)

def nerve_material():
    m = principled("M_Nerve_Membrane_Signal", COL["membrane"], rough=0.35, sss=0.3, sss_radius=(1, 0.5, 0.35), coat=0.3)
    add_bump(m, scale=55.0, strength=0.45, kind="cells", distance=0.02)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    val = nt.nodes.new("ShaderNodeMath"); val.operation = "ADD"; val.name = val.label = "PULSE_X"
    val.inputs[1].default_value = 0.0
    sub = nt.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"
    ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 3.2
    mr.inputs["To Min"].default_value = 1.0; mr.inputs["To Max"].default_value = 0.0
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 2.5
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 9.0
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    nt.links.new(sep.outputs["X"], sub.inputs[0]); nt.links.new(val.outputs[0], sub.inputs[1])
    nt.links.new(sub.outputs[0], ab.inputs[0]); nt.links.new(ab.outputs[0], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], pw.inputs[0]); nt.links.new(pw.outputs[0], mul.inputs[0])
    nt.links.new(mul.outputs[0], b.inputs["Emission Strength"])
    b.inputs["Emission Color"].default_value = srgb((0xFF, 0x24, 0x08))
    # tissue tone at the receptor close-up, glossy medical-yellow nerve along the fiber
    mrx = nt.nodes.new("ShaderNodeMapRange"); mrx.interpolation_type = "SMOOTHSTEP"
    mrx.inputs["From Min"].default_value = 103.0; mrx.inputs["From Max"].default_value = 109.0
    nt.links.new(sep.outputs["X"], mrx.inputs["Value"])
    cmix = nt.nodes.new("ShaderNodeMix"); cmix.data_type = "RGBA"
    cmix.inputs["A"].default_value = srgb(COL["membrane"]); cmix.inputs["B"].default_value = srgb(COL["nerve"])
    nt.links.new(mrx.outputs["Result"], cmix.inputs["Factor"]); nt.links.new(cmix.outputs["Result"], b.inputs["Base Color"])
    return m, val

nerve_m, PULSE_X = nerve_material()
set_mat(nerve, nerve_m); set_mat(nerve_tip, nerve_m)
PX = PULSE_X.inputs[0]
node_key(PX, 1, NX0 - 20)
node_key(PX, T["pulse_start"], NX0 + 1)
node_key(PX, T["pulse_brain"], NX1 + 1)
node_key(PX, T["pulse_brain"] + 30, NX1 + 40)

tissue_m = principled("M_Tissue_Bed_Muscle", (0xD9, 0x8C, 0x7C), rough=0.4, sss=0.3, sss_radius=(1, 0.3, 0.2), coat=0.4)
tnt = tissue_m.node_tree; tb = tnt.nodes["Principled BSDF"]
twv = tnt.nodes.new("ShaderNodeTexWave"); twv.inputs["Scale"].default_value = 0.6; twv.inputs["Distortion"].default_value = 6.0
twv.inputs["Detail"].default_value = 6.0; twv.bands_direction = "X"
ttc = tnt.nodes.new("ShaderNodeTexCoord"); tnt.links.new(ttc.outputs["Object"], twv.inputs["Vector"])
tcr = tnt.nodes.new("ShaderNodeValToRGB")
tcr.color_ramp.elements[0].color = srgb((0x6A, 0x14, 0x12)); tcr.color_ramp.elements[1].color = srgb((0xC4, 0x84, 0x70))
tnt.links.new(twv.outputs["Fac"], tcr.inputs["Fac"]); tnt.links.new(tcr.outputs["Color"], tb.inputs["Base Color"])
tbp = tnt.nodes.new("ShaderNodeBump"); tbp.inputs["Strength"].default_value = 0.5
tnt.links.new(twv.outputs["Fac"], tbp.inputs["Height"]); tnt.links.new(tbp.outputs["Normal"], tb.inputs["Normal"])
me = bpy.data.meshes.new("Tissue_Bed"); bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=120, y_segments=40, size=1.0); bm.to_mesh(me); bm.free()
bed = new_obj("Tissue_Bed", me, C_NERVE, (132, 8, -2.6)); bed.scale = (70, 26, 1)
bd = bed.modifiers.new("Folds", "DISPLACE"); btx = bpy.data.textures.new("Tissue_Folds", "CLOUDS"); btx.noise_scale = 0.12
bd.texture = btx; bd.strength = 1.4; bd.texture_coords = "GLOBAL"
subsurf(bed, 1, 1); smooth(bed); set_mat(bed, tissue_m)
artery_m = principled("M_Artery", (0xB8, 0x04, 0x14), rough=0.2, coat=0.45, sss=0.1)
vein_m = principled("M_Vein", (0x03, 0x2A, 0x8C), rough=0.2, coat=0.45)
for name, mat, off, r in (("Artery_A", artery_m, (0, 3.2, 0.2), 0.9), ("Vein_A", vein_m, (0, 5.5, -0.6), 1.1),
                          ("Artery_B", artery_m, (0, 9.0, 0.8), 0.7), ("Vein_B", vein_m, (0, -3.4, -1.9), 0.8)):
    pts = [Vector((x, off[1] + 0.8 * math.sin(x * 0.11 + off[1]), nerve_z(min(x, NX1)) + off[2] + 0.5 * math.sin(x * 0.07)))
           for x in (80, 100, 120, 140, 160, 180, 200)]
    set_mat(curve_tube(name, C_NERVE, pts, r), mat)

# ---------------- TRPV1 channel (4 subunits around a pore), sits on the nerve membrane
PR = Vector((101.5, 0, nerve_z(101.5) + NERVE_R - 0.06))   # receptor centre on the membrane
REC_S = 0.42
rec = empty("TRPV1_Receptor", C_NERVE, PR, 0.5)
rec.scale = (REC_S, REC_S, REC_S)
prot = principled("M_TRPV1_Protein", COL["protein"], rough=0.18, sss=0.15, coat=0.9,
                  emit=COL["green"], emit_strength=0.0)
add_bump(prot, scale=14.0, strength=0.25)
pb = prot.node_tree.nodes["Principled BSDF"]
mixc = prot.node_tree.nodes.new("ShaderNodeMix"); mixc.data_type = "RGBA"
mixc.inputs["A"].default_value = srgb(COL["protein"]); mixc.inputs["B"].default_value = srgb(COL["green"])
prot.node_tree.links.new(mixc.outputs["Result"], pb.inputs["Base Color"])
REC_GREEN = mixc.inputs["Factor"]
node_key(REC_GREEN, T["dock"], 0.0); node_key(REC_GREEN, T["open"] + 8, 1.0)
node_key(pb.inputs["Emission Strength"], T["dock"], 0.0); node_key(pb.inputs["Emission Strength"], T["open"] + 8, 0.6)
SUBS = []
PROT_TEX = bpy.data.textures.new("Protein_Lumps", "CLOUDS"); PROT_TEX.noise_scale = 0.08
for k in range(4):
    a = k * math.pi / 2 + math.pi / 4
    piv = empty(f"TRPV1_Subunit_{k+1}_pivot", C_NERVE, (0, 0, 0), 0.2)
    piv.parent = rec
    piv.rotation_euler = (0, 0, a)
    # each subunit = a bundle of transmembrane helices (glossy rods) + a rounded top domain
    body_o = uv_sphere(f"TRPV1_Subunit_{k+1}", C_NERVE, (0.36, 0, 0.15), r=1.0, scale=(0.075, 0.075, 0.6), seg=24, rings=16)
    body_o.parent = piv; set_mat(body_o, prot)
    for h, (hx, hy, tilt) in enumerate(((0.13, 0.05, 14), (0.03, 0.15, -12), (0.1, -0.13, 10), (-0.06, -0.08, -16), (0.2, -0.02, 6))):
        hel = uv_sphere(f"TRPV1_Subunit_{k+1}_helix_{h}", C_NERVE, (0, 0, 0), r=1.0, scale=(0.95, 0.95, 0.9 + 0.1 * (h % 2)), seg=24, rings=16)
        hel.parent = body_o; hel.location = (hx / 0.075, hy / 0.075, 0.02 * h); set_mat(hel, prot)
        hel.rotation_euler = (math.radians(tilt), math.radians(tilt * 0.6), 0)
    cap = uv_sphere(f"TRPV1_Subunit_{k+1}_cap", C_NERVE, (0.42, 0, 0.72), r=1.0, scale=(0.24, 0.22, 0.15), seg=24, rings=12)
    cap.parent = piv; set_mat(cap, prot)
    dmd = cap.modifiers.new("Protein_Lumps", "DISPLACE")
    dmd.texture = PROT_TEX; dmd.strength = 0.12; dmd.texture_coords = "GLOBAL"
    subsurf(cap, 1, 2)
    keyv(piv, "rotation_euler", T["dock"], Euler((0, 0, a)))
    # opening: each subunit tilts outward (pore widens)
    keyv(piv, "rotation_euler", T["open"] + 14, Euler((0, 0, a)))
    piv.rotation_euler = (0, 0, a)
    keyv(body_o, "location", T["open"], Vector((0.36, 0, 0.15)))
    keyv(body_o, "location", T["open"] + 14, Vector((0.46, 0, 0.15)))
    keyv(body_o, "rotation_euler", T["open"], Euler((0, 0, 0)))
    keyv(body_o, "rotation_euler", T["open"] + 14, Euler((0, math.radians(10), 0)))
    keyv(cap, "location", T["open"], Vector((0.42, 0, 0.72)))
    keyv(cap, "location", T["open"] + 14, Vector((0.56, 0, 0.72)))
    SUBS.append(body_o)
pore_m = emission_mat("M_Pore_Glow", COL["orange"], 0.0)
pore = cylinder("TRPV1_Pore_Glow", C_NERVE, (0, 0, -0.5), (0, 0, 0.75), 0.14)
pore.parent = rec; set_mat(pore, pore_m)
pore.location = (0, 0, 0.12)
PORE_S = pore_m.node_tree.nodes["Emission"].inputs["Strength"]
node_key(PORE_S, T["open"], 0.0); node_key(PORE_S, T["open"] + 14, 6.0)
keyv(pore, "scale", 1, (0, 0, 0)); keyv(pore, "scale", T["open"], (0, 0, 0)); keyv(pore, "scale", T["open"] + 8, (1, 1, 1))
node_key(PORE_S, T["pulse_start"] + 60, 4.0)

# docking capsaicin molecule
dock_mol = new_obj("Capsaicin_Docking", CAPS_ME, C_NERVE)
DOCK_AT = PR + Vector((-0.22, -0.16, 0.12))
keyv(dock_mol, "scale", T["teleport1"], (0.028,) * 3)
keyv(dock_mol, "location", T["teleport1"], PR + Vector((-0.9, -0.55, 0.9)))
keyv(dock_mol, "location", T["dock"] - 14, PR + Vector((-0.42, -0.3, 0.35)))
keyv(dock_mol, "location", T["dock"], DOCK_AT)
keyv(dock_mol, "rotation_euler", T["teleport1"], Euler((0.6, 1.9, 0.4)))
keyv(dock_mol, "rotation_euler", T["dock"], Euler((math.radians(70), 0, math.radians(35))))

# ions rushing in through the open pore
ion_m = emission_mat("M_Ion_Ca", (0x6F, 0xE0, 0xFF), 4.0)
for i in range(20):
    o = uv_sphere(f"Ion_{i:02d}", C_NERVE, PR, r=0.032, seg=12, rings=6)
    set_mat(o, ion_m)
    f0 = T["open"] + 6 + i * 5
    ang = random.uniform(0, 2 * math.pi)
    start = PR + Vector((math.cos(ang) * 0.5, math.sin(ang) * 0.5, 0.55 + random.uniform(0, 0.25)))
    keyv(o, "scale", f0 - 1, (0, 0, 0)); keyv(o, "scale", f0, (1, 1, 1))
    keyv(o, "location", f0, start)
    keyv(o, "location", f0 + 18, PR + Vector((0, 0, 0.35)))
    keyv(o, "location", f0 + 34, PR + Vector((0, 0, -0.45)))
    keyv(o, "scale", f0 + 33, (1, 1, 1)); keyv(o, "scale", f0 + 34, (0, 0, 0))

# moving light that rides with the signal
pulse_light = bpy.data.lights.new("Signal_Light", "POINT")
pulse_light.color = srgb((0xFF, 0xA0, 0x40))[:3]; pulse_light.shadow_soft_size = 0.6
pl = new_obj("Signal_Light", pulse_light, C_NERVE)
for f, x in ((1, NX0), (T["pulse_start"], NX0 + 1), (T["pulse_brain"], NX1), (T["pulse_brain"] + 20, NX1 + 3)):
    keyv(pl, "location", f, Vector((x, -2.2, nerve_z(min(x, NX1)) + 1.6)))
key(pulse_light, "energy", 1, 0.0); key(pulse_light, "energy", T["pulse_start"] - 1, 0.0)
key(pulse_light, "energy", T["pulse_start"] + 6, 900.0); key(pulse_light, "energy", T["pulse_brain"], 900.0)
key(pulse_light, "energy", T["pulse_brain"] + 20, 0.0)

# ================================================================= SHOT 5 - brain
B = Vector((163.5, 0, 9.0))
brain_m = principled("M_Brain", COL["brain"], rough=0.42, sss=0.35, sss_radius=(1, 0.35, 0.3), coat=0.25)
nt = brain_m.node_tree; bb = nt.nodes["Principled BSDF"]
# gyri: noise-distorted wave bands -> folded ridges + deep sulci
tc2 = nt.nodes.new("ShaderNodeTexCoord")
wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "DIAGONAL"
wv.wave_profile = "SIN"
wv.inputs["Scale"].default_value = 0.55; wv.inputs["Distortion"].default_value = 14.0
wv.inputs["Detail"].default_value = 3.0; wv.inputs["Detail Scale"].default_value = 1.2
nt.links.new(tc2.outputs["Object"], wv.inputs["Vector"])
crease = nt.nodes.new("ShaderNodeMath"); crease.operation = "POWER"; crease.inputs[1].default_value = 0.35
nt.links.new(wv.outputs["Fac"], crease.inputs[0])
bpn = nt.nodes.new("ShaderNodeBump"); bpn.inputs["Strength"].default_value = 1.0; bpn.inputs["Distance"].default_value = 0.6
nt.links.new(crease.outputs[0], bpn.inputs["Height"]); nt.links.new(bpn.outputs["Normal"], bb.inputs["Normal"])
# darker in the sulci
dk = nt.nodes.new("ShaderNodeMix"); dk.data_type = "RGBA"
dk.inputs["A"].default_value = srgb((0x7A, 0x2A, 0x36)); dk.inputs["B"].default_value = srgb(COL["brain"])
nt.links.new(crease.outputs[0], dk.inputs["Factor"]); nt.links.new(dk.outputs["Result"], bb.inputs["Base Color"])
# burning glow: orange/red around point G, strength animated
G = B + Vector((-1.0, -5.3, 2.2))
geo = nt.nodes.new("ShaderNodeNewGeometry")
dist = nt.nodes.new("ShaderNodeVectorMath"); dist.operation = "DISTANCE"
dist.inputs[1].default_value = G
mrg = nt.nodes.new("ShaderNodeMapRange")
mrg.inputs["From Min"].default_value = 0.0; mrg.inputs["From Max"].default_value = 5.5
mrg.inputs["To Min"].default_value = 1.0; mrg.inputs["To Max"].default_value = 0.0
gval = nt.nodes.new("ShaderNodeMath"); gval.operation = "ADD"; gval.inputs[1].default_value = 0.0; gval.name = gval.label = "BRAIN_GLOW"
gm = nt.nodes.new("ShaderNodeMath"); gm.operation = "MULTIPLY"
gm2 = nt.nodes.new("ShaderNodeMath"); gm2.operation = "MULTIPLY"; gm2.inputs[1].default_value = 2.4
nt.links.new(geo.outputs["Position"], dist.inputs[0])
nt.links.new(dist.outputs["Value"], mrg.inputs["Value"])
nt.links.new(mrg.outputs["Result"], gm.inputs[0]); nt.links.new(gval.outputs[0], gm.inputs[1])
nt.links.new(gm.outputs[0], gm2.inputs[0]); nt.links.new(gm2.outputs[0], bb.inputs["Emission Strength"])
ramp = nt.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].color = srgb((0xD5, 0x3E, 0x3E)); ramp.color_ramp.elements[1].color = srgb((0xE5, 0x59, 0x56))
nt.links.new(mrg.outputs["Result"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], bb.inputs["Emission Color"])
node_key(gval.inputs[0], 1, 0.0)
node_key(gval.inputs[0], T["pulse_brain"] - 2, 0.0)
node_key(gval.inputs[0], T["pulse_brain"] + 6, 1.4)
for i, f in enumerate(range(T["pulse_brain"] + 12, T["whip_start"], 12)):   # pulse ~every 0.2-0.4 s
    node_key(gval.inputs[0], f, 0.75 if i % 2 == 0 else 1.25)

brain = empty("Brain", C_BRAIN, B, 1.0)
for side, ys in (("L", -1), ("R", 1)):
    h = uv_sphere(f"Brain_Hemisphere_{side}", C_BRAIN, (0, ys * 2.95, 0), r=1.0, scale=(6.6, 3.0, 4.4), seg=96, rings=48)
    h.parent = brain
    md = h.modifiers.new("Gyri_Displace", "DISPLACE")
    tex = bpy.data.textures.new(f"Gyri_{side}", "MARBLE")
    tex.marble_type = "SHARPER"; tex.noise_scale = 0.45; tex.turbulence = 9.0; tex.noise_depth = 3
    md.texture = tex; md.strength = 0.28; md.mid_level = 0.6; md.texture_coords = "OBJECT"
    subsurf(h, 1, 2)
    set_mat(h, brain_m)
cereb = uv_sphere("Brain_Cerebellum", C_BRAIN, (-5.0, 0, -3.6), r=1.0, scale=(2.2, 4.2, 1.7), seg=64, rings=32)
cereb.parent = brain; set_mat(cereb, brain_m)
stem_b = cylinder("Brain_Stem", C_BRAIN, (NX1 - B.x, 0, nerve_z(NX1) - B.z), (-3.2, 0, -2.6), 1.0)
stem_b.parent = brain; set_mat(stem_b, nerve_m)
stem_b.location = Vector(stem_b.location)

ring_m = emission_mat("M_Pain_Ripple", (0xE5, 0x59, 0x56), 1.6, transparent_by_obj_alpha=True)
nrm = (G - (B + Vector((0, -2.95, 0)))).normalized()
for i in range(3):
    cu = bpy.data.curves.new(f"Ripple_{i}", "CURVE"); cu.dimensions = "3D"
    cu.bevel_depth = 0.035; cu.bevel_resolution = 4
    sp = cu.splines.new("NURBS"); sp.points.add(7)
    for k, pt in enumerate(sp.points):
        a_ = 2 * math.pi * k / 8
        pt.co = (math.cos(a_), math.sin(a_), 0, 1)
    sp.use_cyclic_u = True; sp.order_u = 4; sp.resolution_u = 16
    r = new_obj(f"Pain_Ripple_Ring_{i}", cu, C_BRAIN, G + nrm * 1.1)
    r.rotation_euler = nrm.to_track_quat("Z", "Y").to_euler()
    set_mat(r, ring_m)
    f0 = T["pulse_brain"] + 4 + i * 14
    keyv(r, "scale", f0 - 1, (0, 0, 0))
    keyv(r, "scale", f0, (0.3, 0.3, 0.3)); keyv(r, "scale", f0 + 30, (4.2, 4.2, 4.2))
    r.color = (1, 1, 1, 1); r.keyframe_insert("color", frame=f0)
    r.color = (1, 1, 1, 0); r.keyframe_insert("color", frame=f0 + 30)

# ================================================================= BUT card (parented to camera)
cam_data = bpy.data.cameras.new("CAM_Main")
cam = new_obj("CAM_Main", cam_data, C_RIG)
scene.camera = cam
cam_data.sensor_fit = "VERTICAL"; cam_data.sensor_height = 36.0; cam_data.sensor_width = 20.25
cam_data.clip_start = 0.004; cam_data.clip_end = 400
aim = empty("CAM_Aim_Target", C_RIG, (0, 0, 0), 0.4)
focus = empty("CAM_Focus_Target", C_RIG, (0, 0, 0), 0.25)
tt = cam.constraints.new("TRACK_TO"); tt.target = aim; tt.track_axis = "TRACK_NEGATIVE_Z"; tt.up_axis = "UP_Y"
cam_data.dof.use_dof = True; cam_data.dof.focus_object = focus

card_root = empty("BUT_Card_Root", C_CARD, (0, 0, 0), 0.2)
card_root.parent = cam
card_root.scale = (0.5, 0.5, 0.5)
card_paper = principled("M_Card_Face", (0xFA, 0xFA, 0xFA), rough=0.35, coat=0.3, emit=(0xFA, 0xFA, 0xFA), emit_strength=0.2)
card_edge = principled("M_Card_Edge_Red", (0xE0, 0x1B, 0x1B), rough=0.3, coat=0.5, emit=(0xE0, 0x1B, 0x1B), emit_strength=0.2)
card = rounded_box("BUT_Card", C_CARD, (0, 0, 0), (0.78, 1.32, 0.03), 0.02)
set_mat(card, card_paper)
card.parent = card_root
border = rounded_box("BUT_Card_Border", C_CARD, (0, 0, -0.004), (0.82, 1.36, 0.03), 0.025)
set_mat(border, card_edge); border.parent = card_root
but_txt = text3d("Text_BUT", "BUT…", 0.15, (0, 0.0, 0.016), c=C_CARD, mat=principled("M_Card_Text", (0x10, 0x10, 0x10), rough=0.4),
                 outline=False, extrude=0.18)
but_txt.parent = card_root
# card motion in camera space (camera looks down -Z, card at 1.0 in front fills 35 mm frame)
D = -0.48
keyv(card_root, "location", 1, (0, -1.3, D)); keyv(card_root, "rotation_euler", 1, Euler((math.radians(-75), 0, 0)))
keyv(card_root, "location", T["card_in"], (0, -1.3, D)); keyv(card_root, "rotation_euler", T["card_in"], Euler((math.radians(-75), 0, 0)))
keyv(card_root, "location", T["card_full"], (0, 0, D * 0.93)); keyv(card_root, "rotation_euler", T["card_full"], Euler((0, 0, math.radians(-2))))
MID = T["flip_start"] + 10          # edge-on frame (bible: out-half 5 f + in-half 5 f at 30 fps)
FD = D * 0.86; FS = 0.30       # card shrinks to exactly frame size before it turns (reference: picture-sized card)
keyv(card_root, "scale", T["card_full"], (0.5,) * 3)
keyv(card_root, "location", T["flip_start"], (0, 0, FD)); keyv(card_root, "rotation_euler", T["flip_start"], Euler((0, 0, 0)))
keyv(card_root, "location", MID, (0, 0, FD)); keyv(card_root, "rotation_euler", MID, Euler((0, math.radians(90), 0)))
keyv(card_root, "scale", T["flip_start"], (FS,) * 3); keyv(card_root, "scale", MID, (FS,) * 3); keyv(card_root, "scale", MID + 1, (0, 0, 0))
CONST_KEYS.append((card_root, MID))
# black stage behind the card (reference: pure #000 around the turning card), then the in-half:
# two black panels part from the centre and reveal the new shot (10 f)
black_m = emission_mat("M_Flip_Black", (0, 0, 0), 0.0)
def black_panel(name, w, h):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5); bm.to_mesh(me); bm.free()
    o = new_obj(name, me, C_CARD); set_mat(o, black_m); o.parent = cam; o.scale = (w, h, 1); o.visible_shadow = False
    return o
stage = black_panel("FX_Flip_Black_Stage", 1.1, 1.7)
for f, z in ((1, 5.0), (T["teleport1"] - 1, 5.0), (T["teleport1"], -0.6), (MID, -0.6), (MID + 1, 5.0)):
    keyv(stage, "location", f, (0, 0, z))
CONST_KEYS.append((stage, T["teleport1"] - 1)); CONST_KEYS.append((stage, MID))
HALF_W = 0.85 * 20.25 / 35 / 2      # half frame width at 0.85 in front of the 35 mm camera
for side in (-1, 1):
    pnl = black_panel(f"FX_Flip_Black_Panel_{'L' if side < 0 else 'R'}", HALF_W * 4.4, 1.9)
    keyv(pnl, "location", 1, (0, 0, 5.0)); keyv(pnl, "location", MID, (0, 0, 5.0))
    keyv(pnl, "location", MID + 1, (side * HALF_W * 1.08, 0, -0.84))
    keyv(pnl, "location", T["flip_end"], (side * HALF_W * 3.4, 0, -0.84))
    keyv(pnl, "location", T["flip_end"] + 1, (0, 0, 5.0))
    CONST_KEYS.append((pnl, MID)); CONST_KEYS.append((pnl, T["flip_end"]))


# ================================================================= CAMERA PATH (one flying camera)
def cpos(f, cam_p, aim_p, lens, fstop, focus_p=None, const=False):
    keyv(cam, "location", f, Vector(cam_p))
    keyv(aim, "location", f, Vector(aim_p))
    keyv(focus, "location", f, Vector(focus_p if focus_p is not None else aim_p))
    key(cam_data, "lens", f, lens)
    cam_data.dof.aperture_fstop = fstop
    cam_data.dof.keyframe_insert("aperture_fstop", frame=f)
    if const:
        for idb in (cam, aim, focus, cam_data):
            CONST_KEYS.append((idb, f))

def in_view(cam_p, aim_p, dist, up=0.0, right=0.0):
    """A point `dist` in front of a camera pose, shifted up/right in screen space."""
    cam_p, aim_p = Vector(cam_p), Vector(aim_p)
    fwd = (aim_p - cam_p).normalized()
    rv = fwd.cross(Vector((0, 0, 1))).normalized()
    uv = rv.cross(fwd)
    return cam_p + fwd * dist + uv * up + rv * right

wall_t = 0.42
wall_axis = chili_axis(wall_t)
WALL = wall_axis + Vector((0, -chili_r(wall_t), 0.05))
# camera poses (cam position, aim point) - named so text can be placed in view
P_A, A_A = Vector((0.6, -17.0, -0.8)), Vector((0.35, 0, 0.3))          # hero, frame 1 == frame 900
P_70, A_70 = Vector((0.5, -12.0, 0.6)), Vector((0.3, 0, 1.2))
P_CUT, A_CUT = Vector((0.4, -6.5, 2.5)), Vector((0.25, 0, 2.6))
P_IN1, A_IN1 = chili_axis(0.30) + Vector((0.1, -3.2, 0.0)), chili_axis(0.22) + Vector((0, 0.1, 0))
P_IN2, A_IN2 = chili_axis(0.26) + Vector((0.05, -2.5, 0.1)), chili_axis(0.21) + Vector((0, 0.1, 0))
P_IN3, A_IN3 = chili_axis(0.24) + Vector((0.05, -2.2, 0.1)), chili_axis(0.2) + Vector((0, 0.1, 0))
P_R1, A_R1 = PR + Vector((-0.55, -1.35, 0.75)), PR + Vector((0, 0, 0.25))
P_R2, A_R2 = PR + Vector((-0.28, -1.3, 0.68)), PR + Vector((-0.04, 0, 0.22))
P_R3, A_R3 = PR + Vector((-0.1, -1.6, 0.9)), PR + Vector((0.2, 0, 0.2))
P_N1, A_N1 = PR + Vector((-1.8, -5.0, 3.0)), Vector((NX0 + 12, 0, nerve_z(NX0 + 12) + 0.5))
P_N2, A_N2 = Vector((121, -7.0, 3.6)), Vector((131, 0, nerve_z(131) + 0.6))
P_N3, A_N3 = Vector((139, -10, 5.0)), Vector((152, 0, 4.0))
P_B1, A_B1 = B + Vector((-13, -33, 4.0)), B + Vector((-1.0, 0, 0.8))
P_B2, A_B2 = B + Vector((-11, -28, 3.6)), B + Vector((-1.0, -1.0, 1.0))

# shot 1 - hook (already moving at frame 1), push toward the chili skin
cpos(1, P_A, A_A, 35, 2.8)
cpos(70, P_70, A_70, 35, 2.4)
cpos(T["s1_end"] - 10, P_CUT, A_CUT, 30, 2.0)
# shot 2 - the front half of the chili is cut away (f100-140); push into the placenta macro
cpos(T["wall"] + 30, P_IN1, A_IN1, 28, 4.0)
cpos(T["caps_text"] + 30, P_IN2, A_IN2, 28, 4.0)
CARD_D = 0.45
cpos(T["card_full"] - 10, P_IN3 + Vector((0, -0.05, 0)), A_IN3, 32, 4.0)
cpos(T["card_full"], P_IN3, A_IN3, 35, 1.6, focus_p=in_view(P_IN3, A_IN3, CARD_D))
# hidden join behind the card -> nerve ending with TRPV1
cpos(T["teleport1"], P_IN3 + Vector((-0.02, 0, 0)), A_IN3, 35, 1.6, focus_p=in_view(P_IN3, A_IN3, CARD_D), const=True)
cpos(T["teleport1"] + 1, P_R1, A_R1, 35, 1.6, focus_p=in_view(P_R1, A_R1, CARD_D))
keyv(focus, "location", T["flip_start"], in_view(P_R1, A_R1, CARD_D))
keyv(focus, "location", T["flip_end"] + 6, A_R1)
cpos(T["dock"], P_R2, A_R2, 35, 5.6)
cpos(T["pulse_start"], P_R3, A_R3, 32, 5.6)
cpos(T["pulse_start"] + 40, P_N1, A_N1, 30, 4.0)
cpos(T["signal_text"] + 40, P_N2, A_N2, 30, 4.0)
cpos(T["pulse_brain"] - 30, P_N3, A_N3, 32, 2.2)
cpos(T["pulse_brain"], P_B1, A_B1, 35, 2.8, focus_p=G)
cpos(T["whip_start"], P_B2, A_B2, 38, 3.0, focus_p=G)
# whip: aim swings hard right, join hidden in the blur
cpos(T["teleport2"], P_B2 + Vector((2.5, 0.5, 0.5)), B + Vector((28, -4, 3)), 38, 3.0, focus_p=G, const=True)
cpos(T["teleport2"] + 1, P_A + Vector((-9.0, -3.5, 1.5)), A_A + Vector((-14, -2, 0)), 35, 1.6, focus_p=A_A)
push_dir = (P_A - P_70).normalized()
cpos(T["land"], P_A + push_dir * 1.6 + Vector((-0.6, 0, 0.1)), A_A + Vector((-0.4, 0, 0)), 35, 1.6)
cpos(T["end"], P_A, A_A, 35, 1.6)   # == frame 1 -> seamless loop

flash_m = emission_mat("M_Flash_WhiteOut", (0xFF, 0xF1, 0xDC), 3.0, transparent_by_obj_alpha=True)
me = bpy.data.meshes.new("Flash_Card")
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.2); bm.to_mesh(me); bm.free()
flash = new_obj("FX_Flash_WhiteOut", me, C_RIG); set_mat(flash, flash_m)
flash.parent = cam; flash.location = (0, 0, -0.02)
for f, a_ in ((1, 0.0), (T["teleport2"] - 8, 0.0), (T["teleport2"] - 1, 1.0), (T["teleport2"] + 2, 1.0), (T["teleport2"] + 12, 0.0)):
    flash.color = (1, 1, 1, a_); flash.keyframe_insert("color", frame=f)
flash.visible_shadow = False

# cut-away: the front half swings off toward the camera's right and leaves frame
for f, loc, rz, sc in ((1, (0, 0, 0), 0, 1), (100, (0, 0, 0), 0, 1), (122, (1.6, -2.2, 0.3), -35, 1),
                       (136, (5.0, -4.5, 0.6), -70, 1), (137, (5.0, -4.5, 0.6), -70, 0),
                       (T["teleport2"], (5.0, -4.5, 0.6), -70, 0), (T["teleport2"] + 1, (0, 0, 0), 0, 1)):
    keyv(LID, "location", f, loc); keyv(LID, "rotation_euler", f, Euler((0, 0, math.radians(rz)))); keyv(LID, "scale", f, (sc,) * 3)
CONST_KEYS.append((LID, 136)); CONST_KEYS.append((LID, T["teleport2"]))

# card on screen: stop down so the card and its edge stay sharp (reference card is sharp)
for f, fs in ((T["card_full"] - 4, 8.0), (T["teleport1"], 8.0), (T["teleport1"] + 1, 8.0), (T["flip_end"], 8.0), (T["flip_end"] + 14, 5.6)):
    cam_data.dof.aperture_fstop = fs; cam_data.dof.keyframe_insert("aperture_fstop", frame=f)

# world light: bright in the studio, almost off inside the chili / body
W_STRENGTH.default_value = 1.0

# ================================================================= 3D TEXT (physical, in scene)
def caption(o, cam_p, aim_p, lens, frac=0.5, f=None, cap_px=59.4):
    """Put a size-1 text object where a bible caption sits for this camera pose; returns its scale."""
    d = (Vector(aim_p) - Vector(cam_p)).length * frac
    hv = d * 36.0 / lens
    sc = (cap_px / 1920.0) * hv / 0.72
    # locked to the camera like the reference captions (no smear, no sinking into geometry),
    # but still a lit, extruded 3D object
    o.parent = cam
    for ob in [o] + list(o.children):     # captions: seen by the camera only (no reflections / shadows)
        for attr in ("visible_glossy", "visible_diffuse", "visible_shadow", "visible_transmission", "visible_volume_scatter"):
            if hasattr(ob, attr):
                setattr(ob, attr, False)
    o.location = (0, -0.2586 * hv, -d)    # measured: ascender top y 1470, baseline 1526
    o.rotation_euler = (0, 0, 0)
    if f is not None:
        keyv(o, "location", f, o.location); keyv(o, "rotation_euler", f, o.rotation_euler)
    return sc

def place(o, cam_p, aim_p, dist, up=0.0, right=0.0):
    o.location = in_view(cam_p, aim_p, dist, up, right)
    face_point(o, cam_p)

t_nothot = text3d("Text_S1_NOT_HOT", "Not hot?", 1.0, (0, 0, 0))
sc1 = caption(t_nothot, P_A, A_A, 35, 0.55, f=1)
sc70 = caption(t_nothot, P_70, A_70, 35, 0.55, f=70)
keyv(t_nothot, "scale", 1, (sc1,) * 3); keyv(t_nothot, "scale", 70, (sc70,) * 3)
keyv(t_nothot, "scale", 74, (sc70,) * 3); keyv(t_nothot, "scale", 82, (0, 0, 0))
caption(t_nothot, P_A, A_A, 35, 0.55, f=T["land"] - 1)
pop_in(t_nothot, T["land"], sc1, 16)

t_caps = text3d("Text_S2_CAPSAICIN", "Capsaicin", 1.0, (0, 0, 0))
sc_c = caption(t_caps, P_IN2, A_IN2, 28, 0.62, f=T["caps_text"])
caption(t_caps, P_IN2, A_IN2, 28, 0.62, f=T["caps_text"] + 30)
caption(t_caps, P_IN3 + Vector((0, -0.05, 0)), A_IN3, 32, 0.62, f=T["card_full"] - 10)
pop_in(t_caps, T["caps_text"], sc_c); pop_out(t_caps, T["card_full"] - 6, sc_c)

t_trpv1 = text3d("Text_S4_TRPV1", "TRPV1", 1.0, (0, 0, 0))
sc = caption(t_trpv1, P_R2, A_R2, 35, 0.75)
pop_in(t_trpv1, T["trpv1_text"], sc); pop_out(t_trpv1, T["alarm_text"] - 8, sc)
t_alarm = text3d("Text_S4_HEAT_ALARM_ON", "Heat alarm: on", 1.0, (0, 0, 0))
sc = caption(t_alarm, P_R2, A_R2, 35, 0.75)
pop_in(t_alarm, T["alarm_text"], sc); pop_out(t_alarm, T["pulse_start"] + 34, sc)
t_sig = text3d("Text_S4_SIGNAL", "Signal sent", 1.0, (0, 0, 0))
sc = caption(t_sig, P_N2, A_N2, 30, 0.6)
caption(t_sig, P_N2, A_N2, 30, 0.6, f=T["signal_text"] + 40)
sc_n3 = caption(t_sig, P_N3, A_N3, 32, 0.6 * (A_N2 - P_N2).length / (A_N3 - P_N3).length, f=T["pulse_brain"] - 30)
pop_in(t_sig, T["signal_text"], sc); keyv(t_sig, "scale", T["pulse_brain"] - 30, (sc_n3,) * 3); pop_out(t_sig, T["pulse_brain"] - 24, sc_n3)
t_burn = text3d("Text_S5_BURNING", "Burning!", 1.0, (0, 0, 0))
sc = caption(t_burn, P_B1, A_B1, 35, 0.6)
pop_in(t_burn, T["burning_text"], sc); pop_out(t_burn, T["fooled_text"] - 8, sc)
t_fool = text3d("Text_S5_FOOLED", "Brain fooled", 1.0, (0, 0, 0))
scf = caption(t_fool, P_B2, A_B2, 38, 0.6, f=T["whip_start"])
caption(t_fool, P_B2, A_B2, 37, 0.6, f=T["fooled_text"])
pop_in(t_fool, T["fooled_text"], scf)
keyv(t_fool, "scale", T["teleport2"] - 3, (scf,) * 3); keyv(t_fool, "scale", T["teleport2"] - 2, (0, 0, 0))   # leaves under the white flash
CONST_KEYS.append((t_fool, T["teleport2"] - 3))

# ================================================================= LIGHTS
def area(name, loc, target, power, size, color=(1, 1, 1), c=C_LIGHT, shape="RECTANGLE", size_y=None):
    l = bpy.data.lights.new(name, "AREA")
    l.energy = power; l.color = color; l.shape = shape; l.size = size
    if size_y:
        l.size_y = size_y
    o = new_obj(name, l, c, loc)
    face_point(o, target)
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o

def point(name, loc, power, color=(1, 1, 1), radius=0.2, c=C_LIGHT):
    l = bpy.data.lights.new(name, "POINT")
    l.energy = power; l.color = color; l.shadow_soft_size = radius
    return new_obj(name, l, c, loc)

# studio
area("L_Studio_Key", (7, -12, 6), (0, 0, 0.5), 3000, 12, (1.0, 0.97, 0.93), size_y=12, shape="RECTANGLE")
area("L_Studio_Rim", (-6, 8, 4), (0, 0, 0.5), 900, 10, (0.85, 0.93, 1.0))
area("L_Studio_Fill", (-9, -10, -2), (0, 0, 0.5), 700, 16, (0.9, 0.94, 1.0))
# inside the chili (translucent red glow + a white key on the placenta)
point("L_Inside_Key_Placenta", chili_axis(0.22) + Vector((0.6, -1.6, 0.8)), 8, (1.0, 0.92, 0.8), 0.15)
# nerve / receptor
area("L_Nerve_Key", PR + Vector((-2, -3, 4)), PR, 26, 2.0, (1.0, 0.93, 0.88))
area("L_Nerve_Rim", PR + Vector((2.5, 3, 2)), PR, 45, 2.0, (0.7, 0.85, 1.0))
area("L_Nerve_Track_Key", (128, -10, 12), (128, 0, 1), 2400, 25, (1.0, 0.9, 0.85), size_y=8)
# brain
area("L_Brain_Key", B + Vector((-8, -16, 12)), B, 6500, 14, (1.0, 0.95, 0.92))
area("L_Brain_Rim", B + Vector((10, 12, 8)), B, 6000, 10, (0.75, 0.85, 1.0))
area("L_Brain_Under", B + Vector((-6, -10, -6)), B, 1200, 10, (1.0, 0.7, 0.7))

# ================================================================= interpolation: smooth everywhere, holds on joins
def finish_interpolation():
    ids = set()
    for o in bpy.data.objects: ids.add(o)
    for d in list(bpy.data.cameras) + list(bpy.data.lights) + list(bpy.data.materials) + [world]:
        ids.add(d)
    for d in list(bpy.data.materials):
        if d.node_tree: ids.add(d.node_tree)
    ids.add(world.node_tree)
    for idb in ids:
        for fc in all_fcurves(idb):
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
                kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
            fc.update()
    for fc in all_fcurves(nerve_m.node_tree):
        if "PULSE_X" in fc.data_path:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    for fc in all_fcurves(pl):
        if fc.data_path == "location":
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    for idb, f in CONST_KEYS:
        for fc in all_fcurves(idb):
            for kp in fc.keyframe_points:
                if abs(kp.co.x - f) < 0.01:
                    kp.interpolation = "CONSTANT"
    for idb in (cam, aim, focus):
        for fc in all_fcurves(idb):
            kps = fc.keyframe_points
            if len(kps) > 1:
                kps[0].handle_right_type = "VECTOR"
                kps[-1].handle_left_type = "VECTOR"
            fc.update()
    # whip: linear, fast, so motion blur smears it
    for idb in (cam, aim):
        for fc in all_fcurves(idb):
            for kp in fc.keyframe_points:
                if abs(kp.co.x - T["whip_start"]) < 0.01 or abs(kp.co.x - (T["teleport2"] + 1)) < 0.01:
                    kp.interpolation = "LINEAR" if kp.co.x == T["whip_start"] else "BEZIER"

finish_interpolation()

# ================================================================= RENDER SETTINGS (no render is started)
r = scene.render
scene.render.engine = "BLENDER_EEVEE"
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps, r.fps_base = 60, 1.0
scene.frame_start, scene.frame_end = 1, T["end"]
scene.frame_current = 1
ee = scene.eevee
ee.taa_render_samples = 64
ee.taa_samples = 16
ee.use_raytracing = True
try:
    ee.ray_tracing_options.resolution_scale = "2"
except Exception:
    pass
ee.use_shadows = True
r.use_motion_blur = True
r.motion_blur_shutter = 0.5
r.motion_blur_position = "START"   # keeps hidden joins (constant keys) from smearing
ee.motion_blur_steps = 2
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
try:   # bloom halos on glowing particles (compositor)
    ng = bpy.data.node_groups.new("R20_Compositor", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = ng.nodes.new("CompositorNodeRLayers"); gl = ng.nodes.new("CompositorNodeGlare"); go = ng.nodes.new("NodeGroupOutput")
    gl.inputs["Type"].default_value = "Bloom"
    gl.inputs["Threshold"].default_value = 1.0; gl.inputs["Strength"].default_value = 0.35; gl.inputs["Size"].default_value = 0.6
    ng.links.new(rl.outputs["Image"], gl.inputs["Image"]); ng.links.new(gl.outputs["Image"], go.inputs[0])
    scene.compositing_node_group = ng
except Exception as e:
    print("compositor skipped:", e)
r.film_transparent = False
# output: MP4 H.264 + AAC (sound strips mix in)
r.filepath = "//../../07_Export/R20_chili_####"
try:
    r.image_settings.media_type = "VIDEO"
except Exception:
    pass
try:
    r.image_settings.file_format = "FFMPEG"
    r.ffmpeg.format = "MPEG4"; r.ffmpeg.codec = "H264"
    r.ffmpeg.constant_rate_factor = "HIGH"; r.ffmpeg.ffmpeg_preset = "GOOD"
    r.ffmpeg.audio_codec = "AAC"; r.ffmpeg.audio_bitrate = 256; r.ffmpeg.audio_mixrate = 48000
    r.filepath = "//../../07_Export/R20_chili_v1.mp4"
except Exception as e:
    print("ffmpeg setup skipped:", e)

# ================================================================= SFX strips (if the files exist)
SFX = [  # (file, frame, volume)
    ("01_rumble_open.wav", 1, 0.8), ("02_whoosh_push.wav", 96, 0.9), ("03_skin_squelch_whoosh.wav", 104, 0.9),
    ("04_molecule_bubbles.wav", 160, 0.6), ("05_ting_capsaicin.wav", T["caps_text"], 0.7),
    ("06_card_whoosh.wav", T["card_in"], 0.9), ("07_card_flip_metal.wav", T["card_full"] - 2, 1.0),
    ("08_impact_but.wav", T["card_full"], 0.9), ("07_card_flip_metal.wav", T["flip_start"], 0.9),
    ("09_click_dock.wav", T["dock"], 0.9), ("10_activation_rise.wav", T["open"], 0.8),
    ("11_electric_pulse.wav", T["pulse_start"], 1.0), ("12_signal_travel.wav", T["pulse_start"] + 6, 0.7),
    ("13_deep_impact_brain.wav", T["pulse_brain"], 1.0), ("14_bright_zap.wav", T["pulse_brain"] + 2, 0.8),
    ("15_whip_whoosh.wav", T["whip_start"], 1.0), ("16_final_impact.wav", T["land"], 1.0),
    ("04_molecule_bubbles.wav", 340, 0.45),      # capsaicin drifting toward TRPV1
]
SFX_GAIN = 0.657   # from make_sfx.py: keeps the summed mix at -1.5 dBFS (overlaps would clip at 1.0)
def add_sfx():
    se = scene.sequence_editor_create()
    n = 0
    for i, (fn, f, vol) in enumerate(SFX):
        p = os.path.join(SFX_DIR, fn)
        if not os.path.exists(p):
            continue
        strips = se.strips if hasattr(se, "strips") else se.sequences
        s = strips.new_sound(f"SFX_{i:02d}_{fn[:-4]}", bpy.path.relpath(p) if bpy.data.filepath else p,
                             channel=1 + i, frame_start=f)
        s.volume = vol * SFX_GAIN
        n += 1
    scene.sync_mode = "AUDIO_SYNC"     # timeline playback follows the sound
    print("SFX strips added:", n)

add_sfx()

# ================================================================= save
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = None
if "--out" in argv:
    out = argv[argv.index("--out") + 1]
    if not os.path.isabs(out):
        out = os.path.join(HERE, out)
if out:
    bpy.ops.wm.save_as_mainfile(filepath=out, relative_remap=True)
    # re-point sound strips relative to the saved file
    print("SAVED", out)
