"""Synthesize the sound-effect track for the animation from a cue list. No samples, no downloads.

    python sfx.py cues.json audio.wav <duration_seconds>

cues.json is the list window.CUES from the page: [{"t": 0.12, "type": "hit", "gain": 1}, ...].
Every sound is generated from sine waves and filtered noise, so the track is reproducible.
"""
import json
import sys
import wave

import numpy as np

SR = 48000
rng = np.random.default_rng(7)


def t_axis(dur):
    return np.arange(int(dur * SR)) / SR


def lowpass(x, fc):
    """One-pole low-pass; fc may be a scalar or an array (time-varying cutoff)."""
    a = 1.0 - np.exp(-2.0 * np.pi * np.broadcast_to(np.asarray(fc, dtype=float), x.shape) / SR)
    y = np.empty_like(x)
    z = 0.0
    for i in range(len(x)):
        z += a[i] * (x[i] - z)
        y[i] = z
    return y


def highpass(x, fc):
    return x - lowpass(x, fc)


def hit(f0=95.0, f1=48.0, decay=0.14, dur=0.5, click=0.25):
    t = t_axis(dur)
    f = f1 + (f0 - f1) * np.exp(-t / 0.05)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / decay)
    n = len(t)
    clk = highpass(rng.standard_normal(n), 2000) * np.exp(-t / 0.004) * click
    return np.tanh(1.8 * (body + clk))


def tick(freq=2200.0, dur=0.07):
    t = t_axis(dur)
    tone = np.sin(2 * np.pi * freq * t) * np.exp(-t / 0.012)
    clk = highpass(rng.standard_normal(len(t)), 3000) * np.exp(-t / 0.002) * 0.4
    return 0.6 * (tone + clk)


def paper(dur=0.16):
    t = t_axis(dur)
    n = rng.standard_normal(len(t))
    band = lowpass(n, 5000) - lowpass(n, 900)
    env = (1 - np.exp(-t / 0.003)) * np.exp(-t / 0.045)
    return 1.6 * band * env + 0.25 * hit(150, 90, 0.03, dur, 0.0)


def swipe(dur=0.24):
    t = t_axis(dur)
    env = np.sin(np.pi * t / dur) ** 2
    return 0.5 * highpass(rng.standard_normal(len(t)), 3500) * env


def whoosh(dur=0.42):
    t = t_axis(dur)
    u = t / dur
    fc = 300 + 3400 * np.sin(np.pi * np.clip(u / 0.6, 0, 1) / 2) * np.where(u < 0.6, 1, 1 - (u - 0.6) / 0.4 * 0.8)
    env = np.where(u < 0.6, (u / 0.6) ** 2, (1 - (u - 0.6) / 0.4) ** 1.5)
    return 0.9 * lowpass(rng.standard_normal(len(t)), fc) * env * 3


def stamp():
    t = t_axis(0.5)
    thud = hit(120, 55, 0.09, 0.5, 0.4)
    slap = lowpass(rng.standard_normal(len(t)), 1500) * np.exp(-t / 0.03) * 1.2
    clack = np.pad(tick(700, 0.07), (0, len(t) - int(0.07 * SR)))
    return np.tanh(thud + slap + 0.5 * clack)


def deny(f=160.0):
    t = t_axis(0.2)
    sq = sum(np.sin(2 * np.pi * f * k * t) / k for k in (1, 3, 5, 7))
    gate = ((t < 0.07) | ((t > 0.1) & (t < 0.17))).astype(float)
    return 0.5 * lowpass(sq * gate, 2500)


def riser(dur=1.45):
    t = t_axis(dur)
    u = t / dur
    f = 180 * (900 / 180) ** u
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.35
    air = lowpass(rng.standard_normal(len(t)), 500 + 5500 * u) * 0.8
    return (tone + air) * u ** 2


def lock():
    a = tick(1300, 0.06)
    b = tick(650, 0.08)
    out = np.zeros(int(0.12 * SR))
    out[: len(a)] += a
    off = int(0.03 * SR)
    out[off: off + len(b)] += b
    return out


def deep():
    t = t_axis(1.0)
    return hit(80, 40, 0.32, 1.0, 0.3) + 0.15 * np.sin(2 * np.pi * 160 * t) * np.exp(-t / 0.2)


BANK = {
    "hit": hit, "tick": tick, "paper": paper, "swipe": swipe, "whoosh": whoosh, "stamp": stamp,
    "deny": deny, "riser": riser, "lock": lock, "deep": deep,
}
LEVEL = {"hit": 0.9, "tick": 0.35, "paper": 0.55, "swipe": 0.35, "whoosh": 0.5, "stamp": 1.0,
         "deny": 0.5, "riser": 0.5, "lock": 0.45, "deep": 1.0}


def main():
    cues = json.load(open(sys.argv[1], encoding="utf-8"))
    out_path, duration = sys.argv[2], float(sys.argv[3])
    track = np.zeros(int((duration + 1.5) * SR))
    for i, c in enumerate(sorted(cues, key=lambda c: c["t"])):
        kind = c["type"]
        if kind == "tick":   # vary the pitch a little so repeated ticks do not sound like a machine gun
            snd = tick(2000 + 260 * ((i * 5) % 4))
        else:
            snd = BANK[kind]()
        start = int(c["t"] * SR)
        end = min(len(track), start + len(snd))
        track[start:end] += snd[: end - start] * LEVEL[kind] * c.get("gain", 1.0)
    track = track[: int(duration * SR)]
    peak = np.max(np.abs(track)) or 1.0
    track = np.tanh(1.1 * track / peak) / np.tanh(1.1) * 0.89   # gentle limiter, peak about -1 dBFS
    pcm = (np.clip(track, -1, 1) * 32767).astype(np.int16)
    stereo = np.repeat(pcm[:, None], 2, axis=1)
    with wave.open(out_path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(stereo.tobytes())
    rms = float(np.sqrt(np.mean(track ** 2)))
    print(f"wrote {out_path}: {len(cues)} cues, {duration:.2f} s, peak -1.0 dBFS, rms {20 * np.log10(rms + 1e-9):.1f} dBFS")


if __name__ == "__main__":
    main()
