"""Paint classic Roblox shirt/pants templates (585x559) for the PlotBlox cast from the user's design sheet
(2026-12-08), then build each character with new_character.py (hair borrowed from the bundled cast).

    python tools/paint_cast.py            paint + build all 15 (pb_kai, pb_frost, ...)
    python tools/paint_cast.py pb_kai     just one

Templates go to assets/clothes_pb/<name>_shirt.png / _pants.png. Our own drawings: no brand logos.
"""
import json
import math
import os
import subprocess
import sys

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "clothes_pb")
TORSO_F = (231, 74, 359, 202)          # torso front face on the template
ARMS = [(19, 355, 215, 483), (308, 355, 504, 483)]    # right / left arm (or leg) blocks
TORSO_ALL = (165, 8, 555, 268)
LOW = (0, 280, 585, 559)


def _c(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def _shade(col, k):
    return tuple(max(0, min(255, int(v * k))) for v in col[:3]) + (255,)


def star(d, cx, cy, r, col):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=col)


def flames(d, box, col, rows=1, h=34):
    x0, y0, x1, y1 = box
    w = 14
    for x in range(x0, x1, w):
        d.polygon([(x, y1), (x + w / 2, y1 - h * (0.6 + 0.4 * ((x // w) % 3) / 2)), (x + w, y1)], fill=col)


def shirt(spec):
    im = Image.new("RGBA", (585, 559), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    body, sleeve = _c(spec["body"]), _c(spec.get("sleeve", spec["body"]))
    d.rectangle(TORSO_ALL, fill=body)
    d.rectangle(LOW, fill=sleeve)                       # whole arm band: every face of both arms
    x0, y0, x1, y1 = TORSO_F
    cx = (x0 + x1) / 2
    k = spec.get("kind", "tee")
    if k in ("hoodie", "zip"):
        d.polygon([(cx - 26, y0), (cx, y0 + 26), (cx + 26, y0)], fill=_shade(body, 0.75))      # hood neck
        d.rectangle((cx - 30, y1 - 44, cx + 30, y1 - 14), outline=_shade(body, 0.7), width=3)   # pocket
        d.line((cx - 10, y0 + 22, cx - 12, y0 + 60), fill=_shade(body, 1.4), width=3)          # strings
        d.line((cx + 10, y0 + 22, cx + 12, y0 + 60), fill=_shade(body, 1.4), width=3)
        if k == "zip":
            d.line((cx, y0 + 20, cx, y1), fill=_shade(body, 1.5), width=2)
    if k == "jacket":                                    # open jacket over an inner tee
        inner = _c(spec.get("inner", "#f4f4f4"))
        d.rectangle((cx - 22, y0, cx + 22, y1), fill=inner)
        d.polygon([(cx - 22, y0), (cx - 6, y0 + 40), (cx - 22, y0 + 60)], fill=_shade(body, 0.8))
        d.polygon([(cx + 22, y0), (cx + 6, y0 + 40), (cx + 22, y0 + 60)], fill=_shade(body, 0.8))
    if k == "varsity":
        d.rectangle((cx - 4, y0 + 10, cx + 4, y1), fill=_c("#f4f4f4"))
        for a in ARMS:
            d.rectangle((a[0], a[3] - 10, a[2], a[3]), fill=_shade(body, 0.5))
        d.text((x0 + 82, y0 + 30), spec.get("letter", "R"), fill=_c("#f4f4f4"),
               font=_font(36))
    for sy in spec.get("stripes", []):                   # horizontal stripes across torso + arms (fractions)
        col = _c(spec.get("stripe", "#444444"))
        for (a0, b0, a1, b1) in [TORSO_ALL] + ARMS:
            yy = b0 + (b1 - b0) * sy
            d.rectangle((a0, yy, a1, yy + spec.get("stripe_w", 8)), fill=col)
    if spec.get("star"):
        star(d, cx, y0 + 50, spec.get("star_r", 13), _c(spec["star"]))
    if spec.get("flames"):
        fc = _c(spec["flames"])
        for a in ARMS:
            flames(d, a, fc, h=50)
        flames(d, (x0, y0, x1, y1), fc, h=38)
    if spec.get("chain"):
        d.arc((cx - 24, y0 - 10, cx + 24, y0 + 40), 20, 160, fill=_c("#d9d9d9"), width=3)
        d.rectangle((cx - 3, y0 + 38, cx + 3, y0 + 56), fill=_c("#d9d9d9"))
        d.rectangle((cx - 9, y0 + 43, cx + 9, y0 + 48), fill=_c("#d9d9d9"))
    if spec.get("strap"):                                # bag strap diagonal
        d.line((x0 + 10, y0, x1 - 10, y1), fill=_c(spec["strap"]), width=10)
    if spec.get("pattern") == "flowers":
        import random
        r = random.Random(3)
        for _ in range(60):
            px, py = r.randint(165, 555), r.randint(8, 268)
            for a in [TORSO_ALL]:
                pass
            star(d, px, py, 7, _c("#ffffff"))
        for a in ARMS:
            for _ in range(25):
                star(d, r.randint(a[0], a[2]), r.randint(a[1], a[3]), 6, _c("#ffffff"))
    return im


def pants(spec):
    im = Image.new("RGBA", (585, 559), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    jean = _c(spec["jeans"])
    d.rectangle(TORSO_ALL, fill=jean)
    d.rectangle((165, 74, 555, 90), fill=_c(spec.get("belt", "#1d1d1f")))     # belt line
    d.rectangle(LOW, fill=jean)                         # whole leg band
    if spec.get("shorts"):
        d.rectangle((0, 420, 585, 559), fill=(0, 0, 0, 0))
    else:
        d.rectangle((0, 466, 585, 483), fill=_c(spec.get("shoes", "#f4f4f4")))
    for a in ARMS:
        for x in range(a[0] + 30, a[2], 64):                                   # seams
            d.line((x, a[1], x, a[3]), fill=_shade(jean, 1.25), width=2)
        if spec.get("ripped"):
            d.rectangle((a[0] + 70, a[1] + 40, a[0] + 100, a[1] + 52), fill=_shade(jean, 1.5))
        if spec.get("star"):
            star(d, a[0] + 98, a[1] + 64, 14, _c(spec["star"]))
        if spec.get("flames"):
            flames(d, a, _c(spec["flames"]), h=44)
    if spec.get("chain"):
        d.arc((240, 70, 350, 120), 0, 180, fill=_c("#d9d9d9"), width=3)
    return im


_FONT = {}


def _font(px):
    from PIL import ImageFont
    if px not in _FONT:
        for p in (r"C:\Windows\Fonts\arialbd.ttf",):
            try:
                _FONT[px] = ImageFont.truetype(p, px)
                break
            except Exception:
                _FONT[px] = ImageFont.load_default()
    return _FONT[px]


# name: (hair_from, skin, role, face_extras, shirt spec, pants spec)
CAST = {
    "pb_kai": ("max", "light", "Kai, the hero (black zip hoodie)", [],
               dict(body="#1d1d1f", kind="zip"), dict(jeans="#2b2b2e", ripped=True)),
    "pb_frost": ("grandpa", "light", "Frost, cool quiet rival (white hair, mask)", [],
                 dict(body="#eeeeee", kind="hoodie", flames="#2b2b2e"), dict(jeans="#1d1d1f", star="#f4f4f4")),
    "pb_ace": ("bully", "light", "Ace, the show-off (cross chain)", [],
               dict(body="#1d1d1f", sleeve="#1d1d1f", chain=True), dict(jeans="#5a5a60", ripped=True)),
    "pb_milo": ("remy", "light", "Milo, best friend (striped sweater)", [],
                dict(body="#f0e6d6", stripes=[0.2, 0.32, 0.8], stripe="#5a4a44"), dict(jeans="#9bb4d0")),
    "pb_rex": ("max", "light", "Rex, smart team captain (varsity R)", ["glasses"],
               dict(body="#1d1d1f", sleeve="#f4f4f4", kind="varsity", letter="R"), dict(jeans="#2b2b2e")),
    "pb_blaze": ("kai", "light", "Blaze, the bully (flame hoodie)", [],
                 dict(body="#1d1d1f", kind="zip", flames="#d62828"), dict(jeans="#1d1d1f", flames="#d62828", shoes="#d62828")),
    "pb_nico": ("max", "light", "Nico, the shy kid (white star sweatshirt)", [],
                dict(body="#f4f4f4", star="#5a5a60", star_r=9), dict(jeans="#b5b5ba")),
    "pb_mochi": ("max", "light", "Mochi, cute sidekick (striped shirt, overalls)", [],
                 dict(body="#f4f4f4", stripes=[0.1, 0.25, 0.4, 0.55, 0.7, 0.85], stripe="#1d1d1f", stripe_w=12,
                      strap="#1d1d1f"),
                 dict(jeans="#1d1d1f", star="#f4f4f4")),
    "pb_jay": ("kai", "light", "Jay, the gamer hype friend (navy hoodie)", [],
               dict(body="#1d2a4a", kind="hoodie"), dict(jeans="#b5b5ba")),
    "pb_leo": ("remy", "light", "Leo R., the big brother (red jacket)", [],
               dict(body="#b5202a", kind="jacket"), dict(jeans="#1d1d1f")),
    "pb_shade": ("bully", "light", "Shade, the silent stranger (all black)", [],
                 dict(body="#151517", strap="#2b2b2e"), dict(jeans="#151517", shoes="#1d1d1f", chain=True)),
    "pb_luna": ("mia", "light", "Luna, the popular girl (white star crop)", [],
                dict(body="#f4f4f4", star="#5a5a60", star_r=12), dict(jeans="#e8e8ea", chain=True)),
    "pb_theo": ("remy", "light", "Theo B., the nice older kid (beige jacket)", [],
                dict(body="#c8aa85", kind="jacket"), dict(jeans="#3a2e2a")),
    "pb_vex": ("bully", "light", "Vex, the rebel (flame jacket, chains)", [],
               dict(body="#1d1d1f", kind="jacket", inner="#1d1d1f", flames="#f4f4f4"),
               dict(jeans="#1d1d1f", chain=True, ripped=True)),
    "pb_sunny": ("jax", "light", "Sunny, the joker (flower shirt, shorts)", [],
                 dict(body="#8ec5ff", kind="jacket", pattern="flowers"), dict(jeans="#9bc0e0", shorts=True)),
}

# hair per character (2026-12-08: "everyone has almost same hair"): (items, {item: recolour hex})
SUN, ROUND = 13395037201, 82104552249669
HAIR = {
    "pb_kai": ([78195816190825], {}),
    "pb_frost": ([14921100234], {14921100234: "#f2f2f2"}),
    "pb_ace": ([139952763739095, SUN], {}),
    "pb_milo": ([63690008], {63690008: "#7a4a2c"}),
    "pb_rex": ([106533599599015, ROUND], {}),
    "pb_blaze": ([14603381296, SUN], {14603381296: "#8a1c1c"}),
    "pb_nico": ([11111488248], {11111488248: "#1d1d1f"}),
    "pb_mochi": ([10376960504], {10376960504: "#1d1d1f"}),
    "pb_jay": ([15069727041], {}),
    "pb_leo": ([119537025570923], {119537025570923: "#6b3e26"}),
    "pb_shade": ([15280099803], {15280099803: "#151517"}),
    "pb_luna": ([6794704014], {}),
    "pb_theo": ([78195816190825], {78195816190825: "#8a5a3a"}),
    "pb_vex": ([10154313766, 95848089772705], {10154313766: "#151517", 95848089772705: "#1d1d1f"}),
    "pb_sunny": ([14603381296], {}),
}


def recolour(n, aid, hexcol):
    """Dye a hair/hat texture: keep its light/dark detail, replace the colour."""
    import numpy as np
    f = os.path.join(ROOT, "assets", "avatars_classic", n, "acc_%d.png" % aid)
    if not os.path.exists(f):
        return False
    im = np.asarray(Image.open(f).convert("RGBA")).astype(np.float32)
    lum = (im[..., :3] @ np.array([0.299, 0.587, 0.114], np.float32)) / 255.0
    lum = 0.55 + 0.9 * (lum - lum[im[..., 3] > 0].mean() if (im[..., 3] > 0).any() else lum)
    col = np.array(_c(hexcol)[:3], np.float32)
    im[..., :3] = np.clip(col[None, None, :] * lum[..., None], 0, 255)
    Image.fromarray(im.astype(np.uint8)).save(f)
    jp = os.path.join(ROOT, "assets", "avatars_classic", n, "avatar.json")
    d = json.load(open(jp, encoding="utf8"))
    for a in d.get("accessories", []):
        if a.get("id") == aid:
            a["tint"] = [1, 1, 1]
    json.dump(d, open(jp, "w", encoding="utf8"), indent=1)
    return True


def main():
    os.makedirs(OUT, exist_ok=True)
    names = sys.argv[1:] or list(CAST)
    for n in names:
        hair, skin, role, extras, s, p = CAST[n]
        sp, pp = os.path.join(OUT, n + "_shirt.png"), os.path.join(OUT, n + "_pants.png")
        rel = lambda q: os.path.relpath(q, ROOT).replace(os.sep, "/")   # no local paths in shared specs
        shirt(s).save(sp)
        pants(p).save(pp)
        items, dyes = HAIR[n]
        hair_args = ["--bald"] + [x for i in items for x in ("--hair", str(i))]
        r = subprocess.run([sys.executable, os.path.join(ROOT, "new_character.py"), n, "--like", hair,
                            "--skin", skin, "--height", "1.0", "--role", role,
                            "--shirt", rel(sp), "--pants", rel(pp)] + hair_args, capture_output=True, text=True, cwd=ROOT)
        for aid, hexcol in dyes.items():
            if "Done!" in r.stdout and not recolour(n, aid, hexcol):
                print("  (no texture to dye for %d)" % aid)
        ok = "Done!" in r.stdout
        if ok and extras:
            jp = os.path.join(ROOT, "avatars_classic", n + ".json")
            d = json.load(open(jp, encoding="utf8"))
            d["face_extras"] = extras
            json.dump(d, open(jp, "w", encoding="utf8"), indent=2)
        print("%-9s %s" % (n, "ok" if ok else "FAILED: " + (r.stdout + r.stderr)[-300:]), flush=True)


if __name__ == "__main__":
    main()
