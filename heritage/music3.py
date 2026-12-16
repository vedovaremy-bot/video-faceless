"""Bande son « pub tech » : propre, lumineuse, pulsée (façon pub Apple / tech).
Usage: python3 music3.py <outDir> <duration> [seed]  -> <outDir>/music.wav (+ sound design UI synchronisé sur events.json)
Accords maj7/add9 lumineux, pad pompé (sidechain), arpège pluck filtré, sub-kick doux 4/4, ticks de hi-hat,
montée avant chaque transition, impact grave + « air » sur les claquements, clics d'interface fins."""
import sys, json, wave, numpy as np
out_dir, DUR = sys.argv[1], float(sys.argv[2]); seed = int(sys.argv[3]) if len(sys.argv) > 3 else 7
SR = 44100; n = int(SR * DUR); t = np.arange(n) / SR
rng = np.random.default_rng(seed); out = np.zeros(n)
note = lambda m: 440 * 2 ** ((m - 69) / 12)
BPM = 112; beat = 60 / BPM; bar = beat * 4; s16 = beat / 4
chords = [[53, 57, 60, 64, 67], [57, 60, 64, 67, 71], [50, 57, 60, 64, 65], [48, 55, 59, 62, 64]]  # Fmaj9 · Am9 · Dm9 · Cmaj9
def add(at, sig, amp=1.0):
    a = int(at * SR)
    if a >= n or a + len(sig) <= 0: return
    s0 = max(0, -a); a = max(0, a); b = min(n, a + len(sig) - s0); out[a:b] += amp * sig[s0:s0 + b - a]
def lp(x, fc):  # filtre passe-bas 1 pôle
    a = np.exp(-2 * np.pi * fc / SR); y = np.zeros_like(x); acc = 0.0
    for i in range(len(x)): acc = (1 - a) * x[i] + a * acc; y[i] = acc
    return y
START = 0.55  # la pulsation démarre juste après l'accroche
duck = 1 - 0.55 * np.exp(-((t - START) % beat) * 11) * (t > START)          # pompe sidechain
# pad lumineux (dents de scie douces filtrées)
pad = np.zeros(n)
for i in range(int(np.ceil(DUR / bar)) + 1):
    s0 = i * bar; ch = chords[i % 4]; L = int((bar + 0.6) * SR); tt = np.arange(L) / SR
    env = np.clip(tt / 0.25, 0, 1) * np.clip((bar + 0.6 - tt) / 0.6, 0, 1)
    sig = sum(sum(np.sin(2 * np.pi * k * note(m) * (1 + d / 400) * tt) / k ** 1.6 for k in (1, 2, 3)) for m in ch for d in (-1, 1)) * 0.012
    a = int(s0 * SR); b = min(n, a + L)
    if a < n: pad[a:b] += (sig * env)[:b - a]
out += lp(pad, 2600) * duck
# arpège pluck (doubles-croches, 2 octaves au-dessus)
pat = [0, 2, 4, 1, 3, 2, 4, 3]
k = 0
while START + k * s16 * 2 < DUR - 1.2:
    at = START + k * s16 * 2; ch = chords[int(at // bar) % 4]; m = ch[pat[k % 8] % len(ch)] + 12
    L = int(0.32 * SR); tt = np.arange(L) / SR
    pl = (np.sin(2 * np.pi * note(m) * tt) + 0.35 * np.sin(2 * np.pi * 2 * note(m) * tt)) * np.exp(-tt * 14)
    add(at, pl, 0.05 * (0.8 + 0.2 * (k % 2 == 0)))
    k += 1
# sub-kick doux + hi-hat ticks + clap léger sur 2 et 4
L = int(0.4 * SR); tt = np.arange(L) / SR
kick = np.sin(2 * np.pi * (46 + 70 * np.exp(-tt * 38)) * tt) * np.exp(-tt * 8)
hh = np.diff(np.concatenate([[0], rng.standard_normal(int(0.025 * SR))])) * np.exp(-np.arange(int(0.025 * SR)) / SR * 160)
clap = np.diff(np.concatenate([[0], rng.standard_normal(int(0.12 * SR))])) * np.exp(-np.arange(int(0.12 * SR)) / SR * 30)
k = 0
while START + k * beat < DUR - 1.2:
    at = START + k * beat
    add(at, kick, 0.32)
    add(at + beat / 2, hh, 0.07); add(at + beat / 4 * 3, hh, 0.035)
    if k % 2: add(at, lp(clap, 5000), 0.05)
    k += 1
# sound design UI
def tone(f, dur, decay, amp, sweep=0.0):
    L = int(dur * SR); tt = np.arange(L) / SR
    return amp * np.exp(-tt * decay) * np.sin(2 * np.pi * f * tt * (1 + sweep * np.exp(-tt * 40)))
def air(dur, amp, rise=True):
    L = int(dur * SR); x = np.diff(np.concatenate([[0], rng.standard_normal(L)])); tt = np.arange(L) / SR
    env = (tt / dur) ** 2 if rise else np.exp(-tt * 6)
    return amp * lp(x, 3500) * env
for e in json.load(open(f"{out_dir}/events.json")):
    kd, at = e["kind"], e["t"]
    if at < -0.05: continue
    if kd == "whoosh": add(at - 0.45, air(0.5, 0.9)); add(at + 0.05, air(0.35, 0.35, False))
    elif kd == "hit": add(at, tone(50, 0.9, 5, 0.6)); add(at, air(0.4, 0.5, False)); add(at, tone(196, 0.5, 9, 0.08))
    elif kd == "pop":  # tic de verre, 2 partiels
        add(at, tone(1760, 0.18, 30, 0.07)); add(at, tone(2637, 0.14, 38, 0.04)); add(at, tone(220, 0.08, 40, 0.05))
    elif kd == "check": add(at, tone(1318, 0.25, 18, 0.07)); add(at + 0.06, tone(1976, 0.3, 14, 0.05))
    elif kd == "type":
        for j in range(int(e.get("d", 0.6) / 0.07)):
            c = np.diff(np.concatenate([[0], rng.standard_normal(int(0.012 * SR))])); add(at + j * 0.07 + rng.uniform(0, .015), c, 0.06)
    elif kd in ("like", "ding"): add(at, tone(1568, 0.5, 8, 0.07)); add(at + 0.05, tone(2349, 0.5, 9, 0.04))
fade = np.clip((DUR - t) / 1.2, 0, 1) * np.clip(t / 0.03, 0, 1)
out *= fade; out = out / np.max(np.abs(out)) * 0.85
st = np.stack([out, np.roll(out, 220) * 0.96], 1)
w = wave.open(f"{out_dir}/music.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((st * 32767).astype("<i2").tobytes()); w.close()
