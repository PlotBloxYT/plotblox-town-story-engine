"""Play Roblox's own R6 animations (assets/anims/r6.json, exported by `python -m rbx.anims`) on our actors.
Added 2026-12-09: the real walk, run, idle, wave, cheer, laugh, dance, clap, point, sit, sleep, eat, drink...

    import rbxclip
    rbxclip.play(a, t0, "wave")                       # once, blends in/out over 0.15 s
    rbxclip.play(a, t0, "dance", t1=t0 + 3)           # loops until t1
    rbxclip.play(a, t0, "walk", t1=t2, speed=1.2)     # with a walk's root motion from walk.py underneath

A clip REPLACES the body channels it drives (torso, head, arms, legs) with weight 0..1; the root (position, yaw)
stays ours, so walking paths, turns and camera framing keep working.
Each Roblox Pose is a Motor6D Transform = CFrame.Angles(raise, twist, swing) in the joint frame (see anim.py
JOINT_ORDER); decoded as R = Rx(a) Ry(b) Rz(c). Right side: swing = c; left side mirrored: swing = -c.
"""
import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_DATA = None
SIGN = {  # channel: (decoded component index a=0 b=1 c=2, sign)   - tuned on renders 2026-12-09
    "rarm.swing": (2, 1), "rarm.raise": (0, 1), "rarm.twist": (1, 1),
    "larm.swing": (2, -1), "larm.raise": (0, -1), "larm.twist": (1, -1),
    "rleg.swing": (2, 1), "rleg.raise": (0, 1), "rleg.twist": (1, 1),
    "lleg.swing": (2, -1), "lleg.raise": (0, -1), "lleg.twist": (1, -1),
    "torso.pitch": (0, 1), "torso.roll": (1, 1), "torso.twist": (2, 1),
    "head.nod": (0, 1), "head.tilt": (1, 1), "head.turn": (2, 1),
}
PART = {"rarm": "Right Arm", "larm": "Left Arm", "rleg": "Right Leg", "lleg": "Left Leg", "torso": "Torso",
        "head": "Head"}


def data():
    global _DATA
    if _DATA is None:
        _DATA = json.load(open(os.path.join(ROOT, "assets", "anims", "r6.json")))
    return _DATA


def names():
    return sorted(data())


def _dec(m):
    r00, r01, r02, r10, r11, r12, r20, r21, r22 = m[3:12]
    b = math.degrees(math.asin(max(-1.0, min(1.0, r02))))
    a = math.degrees(math.atan2(-r12, r22))
    c = math.degrees(math.atan2(-r01, r00))
    return a, b, c


def _frames(name):
    """[(time, {channel: deg})] for a clip (cached)."""
    d = data()[name]
    if "_dec" not in d:
        out = []
        for i, tm in enumerate(d["times"]):
            ch = {}
            for c, (k, sg) in SIGN.items():
                ch[c] = sg * _dec(d["tracks"][PART[c.split(".")[0]]][i])[k]
            out.append((tm, ch))
        d["_dec"] = out
    return d["_dec"]


def pose_at(name, u):
    """Channels of clip `name` at clip time u (seconds), linear between keyframes; angles unwrapped."""
    fr = _frames(name)
    if u <= fr[0][0]:
        return dict(fr[0][1])
    for (t0, a), (t1, b) in zip(fr, fr[1:]):
        if u <= t1:
            k = 0.0 if t1 <= t0 else (u - t0) / (t1 - t0)
            k = k * k * (3 - 2 * k)                  # Roblox default easing between poses is smooth-ish
            out = {}
            for c in a:
                d = (b[c] - a[c] + 180.0) % 360.0 - 180.0
                out[c] = a[c] + d * k
            return out
    return dict(fr[-1][1])


def play(a, t0, name, t1=None, speed=1.0, blend=0.15, weight=1.0, only=None):
    """Play clip `name` on actor a from t0. Loops until t1 when the clip loops (or t1 is given); otherwise plays
    once. only: list of groups to drive (e.g. ["rarm", "larm"] for an arm-only wave over a walk). Returns end."""
    d = data()[name]
    L = max(1e-3, d["length"])
    loop = d.get("loop", True) or t1 is not None
    end = t1 if t1 is not None else t0 + L / speed
    groups = set(only) if only else None

    def fn(actor, t):
        if t < t0 - 1e-6 or t > end + blend:
            return 0.0, None
        w = min(1.0, (t - t0) / blend if blend else 1.0)
        if t > end:
            w = max(0.0, 1.0 - (t - end) / blend)
        u = (t - t0) * speed
        u = (u % L) if loop else min(u, L)
        vals = pose_at(name, u)
        if groups:                                   # "rarm" = a whole limb, "torso.twist" = one channel
            vals = {c: v for c, v in vals.items() if c.split(".")[0] in groups or c in groups}
        return w * weight, vals
    a.clips.append(fn)
    return end
