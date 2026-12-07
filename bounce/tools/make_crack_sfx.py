"""Make our own "crack" sound effects (a rock splitting): assets/sfx/crack_0..3.wav and crack_big_0..1.wav.

    python bounce/tools/make_crack_sfx.py

Each crack = a sharp broadband snap + a crunchy filtered-noise tail (stone grinding) + a low body thump.
"crack_big" adds a longer rumble for the climax. Synthesised here, so it is 100% ours (no licence issues).
"""
import os
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "sfx")
SR = 48000


def lp(x, a):                      # one-pole low-pass, a in 0..1 (higher = darker)
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc = a * acc + (1 - a) * v
        y[i] = acc
    return y


def crack(seed, big=False):
    rng = np.random.default_rng(seed)
    n = int(SR * (1.4 if big else 0.55))
    t = np.arange(n) / SR
    out = np.zeros(n)
    # 1) the snap: a few very short clicks a few ms apart
    for k in range(rng.integers(2, 5)):
        i0 = int(SR * (0.002 + k * rng.uniform(0.004, 0.012)))
        L = int(SR * 0.006)
        burst = rng.standard_normal(L) * np.exp(-np.arange(L) / (SR * 0.0012))
        out[i0:i0 + L] += burst * (1.0 - 0.2 * k)
    # 2) crunchy tail: band-limited noise with random grit spikes
    tail = rng.standard_normal(n) * np.exp(-t / (0.25 if big else 0.09))
    grit = (rng.random(n) < 0.004) * rng.standard_normal(n) * 3 * np.exp(-t / (0.35 if big else 0.12))
    tail = lp(tail + grit, 0.55) - lp(tail + grit, 0.97)          # band-pass ~ 300 Hz - 4 kHz
    out += tail * 0.9
    # 3) body thump
    f = 70 + 50 * np.exp(-t * 30)
    out += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (0.18 if big else 0.07)) * (1.2 if big else 0.7)
    if big:                                                      # rumble of the ground shaking
        rum = lp(rng.standard_normal(n), 0.995) * 25 * np.minimum(1, t / 0.05) * np.exp(-t / 0.6)
        out += rum
    out /= np.abs(out).max() + 1e-9
    fade = int(0.02 * SR)
    out[-fade:] *= np.linspace(1, 0, fade)
    return out * 0.95


def crunch(seed):
    """A cookie bite: a dense cluster of tiny crisp crackles (bright, 1-6 kHz) over ~0.22 s + a soft low chew."""
    rng = np.random.default_rng(seed)
    n = int(SR * 0.32)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for _ in range(rng.integers(40, 70)):                      # the crackles
        i0 = int(SR * rng.uniform(0.0, 0.22) ** 1.3)
        L = int(SR * rng.uniform(0.0008, 0.003))
        if i0 + L >= n:
            continue
        out[i0:i0 + L] += rng.standard_normal(L) * np.exp(-np.arange(L) / (L * 0.3)) * rng.uniform(0.3, 1.0)
    out = out - lp(out, 0.85)                                  # keep it crisp (cut the lows)
    env = np.minimum(1, t / 0.004) * np.exp(-t / 0.11)
    chew = lp(rng.standard_normal(n), 0.97) * 6 * env          # soft mouth/chew body
    out = out * 1.2 + chew * 0.5
    out /= np.abs(out).max() + 1e-9
    fade = int(0.02 * SR)
    out[-fade:] *= np.linspace(1, 0, fade)
    return out * 0.9


def write(path, a):
    w = wave.open(path, "wb")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((a * 32767).astype(np.int16).tobytes()); w.close()


if __name__ == "__main__":
    for k in range(4):
        write(os.path.join(OUT, "crack_%d.wav" % k), crack(100 + k))
    for k in range(2):
        write(os.path.join(OUT, "crack_big_%d.wav" % k), crack(200 + k, big=True))
    for k in range(4):
        write(os.path.join(OUT, "crunch_%d.wav" % k), crunch(300 + k))
    print("made crack_0..3, crack_big_0..1 and crunch_0..3 in", OUT)
