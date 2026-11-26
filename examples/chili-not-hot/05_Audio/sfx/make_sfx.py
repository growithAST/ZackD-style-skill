"""
R20 sound effects, synthesized from scratch (numpy + scipy). Free, local, no samples, no credits.
Writes 16 WAVs (48 kHz, 16-bit, stereo) next to this file + SFX_mix_preview.wav (the whole 15 s
timeline, placed at the same frames as the Blender sound strips).

Run (from the repo root, with the repo's .venv python):  python examples/chili-not-hot/05_Audio/sfx/make_sfx.py
"""
import os, wave
import numpy as np
from scipy import signal

SR = 48000
OUT = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(20)


def t_(dur):
    return np.arange(int(SR * dur)) / SR


def env_ad(n, a=0.005, d=None, curve=4.0):
    """attack (s) then exponential decay to the end."""
    e = np.ones(n)
    na = max(1, int(SR * a))
    e[:na] = np.linspace(0, 1, na)
    k = np.linspace(0, 1, n - na)
    e[na:] = np.exp(-curve * k) if d is None else np.exp(-k * (n - na) / SR / d)
    return e


def fade(x, fi=0.003, fo=0.02):
    n = len(x); a = int(SR * fi); b = int(SR * fo)
    x = x.copy()
    if a: x[:a] *= np.linspace(0, 1, a)[:, None] if x.ndim == 2 else np.linspace(0, 1, a)
    if b: x[-b:] *= np.linspace(1, 0, b)[:, None] if x.ndim == 2 else np.linspace(1, 0, b)
    return x


def bp(x, lo, hi, order=2):
    sos = signal.butter(order, [lo, hi], btype="band", fs=SR, output="sos")
    return signal.sosfilt(sos, x)


def lp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, btype="low", fs=SR, output="sos"), x)


def hp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, btype="high", fs=SR, output="sos"), x)


def sweep_bp(x, f0, f1, q=2.0, chunk=0.01, curve=1.0):
    """band-pass whose centre glides f0 -> f1 (overlap-add, Hann windows)."""
    n = len(x); hop = int(SR * chunk); win = np.hanning(hop * 2)
    y = np.zeros(n + hop * 2)
    for i, s in enumerate(range(0, n, hop)):
        seg = x[s:s + hop * 2]
        if len(seg) < hop * 2:
            seg = np.pad(seg, (0, hop * 2 - len(seg)))
        k = min(s / max(n - 1, 1), 1.0) ** curve
        fc = f0 * (f1 / f0) ** k
        lo, hi = fc / (1 + 1 / q), min(fc * (1 + 1 / q), SR / 2 - 100)
        y[s:s + hop * 2] += bp(seg * win, lo, hi)
    return y[:n]


def reverb(x, dur=0.8, mix=0.25, bright=6000):
    ir = rng.standard_normal(int(SR * dur)) * np.exp(-np.linspace(0, 7, int(SR * dur)))
    ir = lp(ir, bright)
    ir /= np.abs(ir).sum() ** 0.5 * 8
    wet = signal.fftconvolve(x, ir)[:len(x) + int(SR * dur)]
    dry = np.pad(x, (0, len(wet) - len(x)))
    return dry * (1 - mix) + wet * mix


def stereo(x, pan=0.0, width=0.0):
    """pan -1..1 (float or per-sample array); width adds a short decorrelated delay on the right."""
    pan = np.broadcast_to(np.asarray(pan, dtype=float), x.shape)
    l = x * np.cos((pan + 1) * np.pi / 4); r = x * np.sin((pan + 1) * np.pi / 4)
    if width:
        d = int(SR * 0.012 * width); r = np.concatenate([np.zeros(d), r[:-d]]) * 0.9 + r * 0.1
    return np.stack([l, r], 1) * np.sqrt(2)


def boom(dur, f0=120, f1=38, drop=0.25, sub=1.0):
    t = t_(dur)
    f = f1 + (f0 - f1) * np.exp(-t / drop)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * env_ad(len(t), 0.002, dur * 0.35) * sub
    click = hp(rng.standard_normal(len(t)), 1500) * env_ad(len(t), 0.0005, 0.012) * 0.6
    thump = lp(rng.standard_normal(len(t)), 400) * env_ad(len(t), 0.001, 0.08) * 1.5
    return body + click + thump


def whoosh(dur, f0, f1, peak=0.55, q=1.6, pan0=-0.7, pan1=0.7):
    n = int(SR * dur)
    x = sweep_bp(rng.standard_normal(n), f0, f1, q=q)
    k = np.linspace(0, 1, n)
    e = np.where(k < peak, (k / peak) ** 2.2, ((1 - k) / (1 - peak)) ** 1.6)
    return stereo(x * e, np.linspace(pan0, pan1, n), 0.4)


def metal(dur, freqs, decays, amp=1.0):
    t = t_(dur)
    y = sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t / d) for f, d in zip(freqs, decays))
    y += hp(rng.standard_normal(len(t)), 3000) * env_ad(len(t), 0.0005, 0.01) * 0.8
    return y * amp


def norm(x, peak_db=-1.0):
    p = np.abs(x).max()
    return x / p * 10 ** (peak_db / 20) if p > 0 else x


DRIVE = {"03_skin_squelch_whoosh.wav": 5.0, "07_card_flip_metal.wav": 2.5, "08_impact_but.wav": 2.0,
         "09_click_dock.wav": 3.0, "11_electric_pulse.wav": 3.0, "12_signal_travel.wav": 2.0,
         "13_deep_impact_brain.wav": 1.8, "14_bright_zap.wav": 2.0}


def write(name, x, peak_db=-1.0):
    x = fade(x if x.ndim == 2 else stereo(x), 0.002, 0.03)
    x = norm(x, 0.0)
    d = DRIVE.get(name, 1.0)       # soft saturation lifts quiet, peaky sounds (sparks, clicks) to sit with the rest
    if d > 1.0:
        x = np.tanh(x * d) / np.tanh(d)
    x = norm(x, peak_db - (0.8 if d > 1.0 else 0.0))   # headroom for inter-sample peaks after saturation
    with wave.open(os.path.join(OUT, name), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
    return x


SFX = {}

# 01 deep cinematic rumble bed (3.2 s): low noise + 41 Hz swell
t = t_(3.2)
rum = lp(rng.standard_normal(len(t)), 120, 4) * 3 + np.sin(2 * np.pi * 41 * t) * 0.5 + np.sin(2 * np.pi * 61.5 * t) * 0.2
rum *= np.minimum(t / 0.25, 1) * np.exp(-np.maximum(t - 2.2, 0) * 2.5)
SFX["01_rumble_open.wav"] = write("01_rumble_open.wav", stereo(rum, 0, 1.0), -3)

# 02 smooth whoosh (the lid swings away), 0.9 s
SFX["02_whoosh_push.wav"] = write("02_whoosh_push.wav", whoosh(0.9, 250, 2200, 0.6, 1.4, -0.3, 0.8), -2)

# 03 wet tear: crackly filtered noise + falling squelch tone, 0.6 s
t = t_(0.6)
crackle = bp(rng.standard_normal(len(t)), 600, 4000) * (rng.random(len(t)) < 0.08) * 3
tear = bp(rng.standard_normal(len(t)), 300, 2500) * env_ad(len(t), 0.01, 0.18)
squelch = np.sin(2 * np.pi * np.cumsum(90 + 260 * np.exp(-t / 0.08)) / SR) * env_ad(len(t), 0.004, 0.12)
SFX["03_skin_squelch_whoosh.wav"] = write("03_skin_squelch_whoosh.wav", stereo(reverb(tear + crackle * env_ad(len(t), 0.01, 0.25) + squelch * 0.8, 0.4, 0.2), 0.3, 0.6), -2)

# 04 molecular bubbling: 40 rising "bloops", 2.2 s
n = int(SR * 2.2); bub = np.zeros(n)
for _ in range(40):
    s = int(rng.uniform(0, 2.0) * SR); d = rng.uniform(0.03, 0.08); tt = t_(d)
    f = rng.uniform(500, 1400) * (1 + 1.8 * tt / d)
    b = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d) ** 2 * rng.uniform(0.3, 1)
    bub[s:s + len(b)] += b[: n - s]
bub *= np.minimum(np.linspace(0, 2.2, n) / 0.3, 1)
SFX["04_molecule_bubbles.wav"] = write("04_molecule_bubbles.wav", stereo(reverb(bub, 0.5, 0.3), 0, 1.0), -4)

# 05 bright "ting" (Capsaicin): inharmonic bell, 1.4 s
t = t_(1.4)
ting = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, a, d in ((2093, 1, 0.5), (2093 * 2.76, 0.4, 0.2), (2093 * 5.4, 0.2, 0.08), (1046, 0.25, 0.7)))
SFX["05_ting_capsaicin.wav"] = write("05_ting_capsaicin.wav", stereo(reverb(ting * env_ad(len(t), 0.002), 0.7, 0.3), 0.1, 0.5), -4)

# 06 short whoosh (card rises), 0.45 s
SFX["06_card_whoosh.wav"] = write("06_card_whoosh.wav", whoosh(0.45, 300, 3500, 0.75, 1.8, 0.0, 0.0), -2)

# 07 metallic card flip: inharmonic plate partials + snap, 0.5 s
SFX["07_card_flip_metal.wav"] = write("07_card_flip_metal.wav",
    stereo(reverb(metal(0.5, (523, 1381, 2417, 3702, 5130), (0.12, 0.08, 0.06, 0.04, 0.03)), 0.35, 0.2), 0, 0.5), -2)

# 08 cinematic impact (BUT...), 1.6 s
SFX["08_impact_but.wav"] = write("08_impact_but.wav", stereo(reverb(boom(1.6, 140, 42, 0.18), 1.0, 0.25, 3000), 0, 0.8), -1)

# 09 click/snap (capsaicin docks): sharp click + small thunk, 0.35 s
t = t_(0.35)
clk = hp(rng.standard_normal(len(t)), 2500) * env_ad(len(t), 0.0003, 0.006) * 1.5
thk = np.sin(2 * np.pi * np.cumsum(180 + 400 * np.exp(-t / 0.01)) / SR) * env_ad(len(t), 0.001, 0.05)
SFX["09_click_dock.wav"] = write("09_click_dock.wav", stereo(reverb(clk + thk, 0.3, 0.15), -0.2, 0.3), -3)

# 10 rising activation tone (channel opens): sweep 220 -> 1320 Hz with shimmer, 0.8 s
t = t_(0.8)
f = 220 * (6 ** (t / 0.8))
act = (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * np.sin(2 * np.pi * np.cumsum(f * 2.01) / SR)) * (0.6 + 0.4 * np.sin(2 * np.pi * 18 * t))
act *= np.minimum(t / 0.6, 1) * np.exp(-np.maximum(t - 0.65, 0) * 20)
SFX["10_activation_rise.wav"] = write("10_activation_rise.wav", stereo(reverb(act, 0.5, 0.25), 0, 0.6), -4)

# 11 bright electrical pulse: buzz + crackle burst, 0.6 s
t = t_(0.6)
buzz = signal.square(2 * np.pi * 110 * t) * 0.5 + signal.sawtooth(2 * np.pi * 220.7 * t) * 0.3
buzz = bp(buzz, 150, 5000) * env_ad(len(t), 0.002, 0.15)
crk = hp(rng.standard_normal(len(t)), 2000) * (rng.random(len(t)) < 0.05) * env_ad(len(t), 0.001, 0.2) * 3
SFX["11_electric_pulse.wav"] = write("11_electric_pulse.wav", stereo(reverb(buzz + crk, 0.4, 0.2), -0.5, 0.5), -1)

# 12 crackling signal travel (3.4 s): sparse sparks + rising hum, pans left -> right
t = t_(3.4); n = len(t)
spark = np.zeros(n)
for st in np.sort(rng.uniform(0, 3.3, 70)):            # ~20 discrete sparks per second
    d = rng.uniform(0.004, 0.012); m = int(SR * d); i0 = int(st * SR)
    burst = bp(rng.standard_normal(m), rng.uniform(1500, 3000), rng.uniform(5000, 9000)) * np.exp(-np.linspace(0, 6, m))
    spark[i0:i0 + m] += burst[: n - i0] * rng.uniform(0.4, 1.0)
hum = np.sin(2 * np.pi * np.cumsum(90 * (2.2 ** (t / 3.4))) / SR) * 0.5 + np.sin(2 * np.pi * np.cumsum(180.5 * (2.2 ** (t / 3.4))) / SR) * 0.2
trav = (spark + hum) * np.minimum(t / 0.2, 1) * np.minimum((3.4 - t) / 0.15, 1)
SFX["12_signal_travel.wav"] = write("12_signal_travel.wav", stereo(trav, np.linspace(-0.8, 0.8, n), 0.4), -5)

# 13 deep impact (signal hits the brain), 2.4 s
SFX["13_deep_impact_brain.wav"] = write("13_deep_impact_brain.wav", stereo(reverb(boom(2.4, 110, 32, 0.3, 1.3), 1.4, 0.3, 2500), 0, 1.0), -1)

# 14 bright zap: falling sweep + noise, 0.4 s
t = t_(0.4)
zap = np.sin(2 * np.pi * np.cumsum(800 + 3600 * np.exp(-t / 0.05)) / SR) * env_ad(len(t), 0.001, 0.1)
zap += hp(rng.standard_normal(len(t)), 4000) * env_ad(len(t), 0.001, 0.04) * 0.6
SFX["14_bright_zap.wav"] = write("14_bright_zap.wav", stereo(reverb(zap, 0.5, 0.25), 0.3, 0.5), -3)

# 15 big whip whoosh (into the flash), 0.55 s
SFX["15_whip_whoosh.wav"] = write("15_whip_whoosh.wav", whoosh(0.55, 400, 6000, 0.7, 1.3, -0.9, 0.9), -1)

# 16 satisfying final impact: boom + bright shimmer tail, 2.6 s
t = t_(2.6)
shim = sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t / d) * a for f, a, d in ((1318, 0.25, 0.9), (1975, 0.18, 0.7), (2637, 0.12, 0.5)))
fin = boom(2.6, 150, 40, 0.22, 1.2) + shim
SFX["16_final_impact.wav"] = write("16_final_impact.wav", stereo(reverb(fin, 1.2, 0.3, 4000), 0, 1.0), -1)

# ---- whole-timeline preview mix (same frames + volumes as the Blender strips, 60 fps)
T = dict(caps_text=205, card_in=292, card_full=308, flip_start=326, dock=440, open=446, pulse_start=482,
         pulse_brain=690, whip_start=772, land=800)
PLACE = [("01_rumble_open.wav", 1, 0.8), ("02_whoosh_push.wav", 96, 0.9), ("03_skin_squelch_whoosh.wav", 104, 0.9),
         ("04_molecule_bubbles.wav", 160, 0.6), ("05_ting_capsaicin.wav", T["caps_text"], 0.7),
         ("06_card_whoosh.wav", T["card_in"], 0.9), ("07_card_flip_metal.wav", T["card_full"] - 2, 1.0),
         ("08_impact_but.wav", T["card_full"], 0.9), ("07_card_flip_metal.wav", T["flip_start"], 0.9),
         ("09_click_dock.wav", T["dock"], 0.9), ("10_activation_rise.wav", T["open"], 0.8),
         ("11_electric_pulse.wav", T["pulse_start"], 1.0), ("12_signal_travel.wav", T["pulse_start"] + 6, 0.7),
         ("13_deep_impact_brain.wav", T["pulse_brain"], 1.0), ("14_bright_zap.wav", T["pulse_brain"] + 2, 0.8),
         ("15_whip_whoosh.wav", T["whip_start"], 1.0), ("16_final_impact.wav", T["land"], 1.0),
         ("04_molecule_bubbles.wav", 340, 0.45)]   # molecule drifting in toward TRPV1
mix = np.zeros((int(SR * 15.0), 2))
for fn, f, vol in PLACE:
    s = int((f - 1) / 60 * SR); x = SFX[fn] * vol
    e = min(len(mix), s + len(x)); mix[s:e] += x[: e - s]
raw_peak = np.abs(mix).max()
print("unnormalised mix peak %.2f dBFS -> strip gain %.3f" % (20 * np.log10(raw_peak), 10 ** (-1.5 / 20) / raw_peak))
mix = norm(mix, -1.0)
with wave.open(os.path.join(OUT, "SFX_mix_preview.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes())
print("wrote", len(SFX), "SFX + SFX_mix_preview.wav to", OUT)
