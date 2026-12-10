# scene_cracking.py - PlotBlox x Snx example (5 s): "In this town, everybody's cracking up. Except me."
# Our pb_ cast (real Roblox clothes + hair) on the Snx rig, Roblox's own laugh / big laugh / clap clips, the Snx
# sunny street, Snx camera grammar (linear push + roll creep, crash push on the key word) at PlotBlox pace.
# Copy this file as the start of any Snx-mode scene:  python snx/run.py <name> new
import sys, os, math, random
SNX = os.environ.get("SNX_HOME") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in ("", "snx-style/scripts", "snx-style-camera-movement/scripts", "snx-style-3d-bugs-check/scripts"):
    p = os.path.join(SNX, p)
    if p not in sys.path:
        sys.path.insert(0, p)
import bpy
from mathutils import Vector
import snx_config as cfg
import bd, mod_cam
import pb_bridge as pb, pb_world as W

OUT = os.path.join(os.environ.get("BD_OUT") or cfg.project("builds"), "")
os.makedirs(OUT, exist_ok=True)
F = bd.F
END = F(5.0)
sc = bd.reset(END)
ENV, PROPS, CHARS, CAMS = [bd.coll(n) for n in ("ENV", "PROPS", "CHARS", "CAMS")]
rnd = random.Random(5)

W.sunny_day(ENV)
W.suburb_street(ENV, PROPS)

# ---------------------------------------------------------------- people (pb_ cast + classic cast)
# words (s): In .15 this .25 town .42 | everybody's .74 cracking 1.26 up 1.72 | Except 3.00 me 3.50
LAUGH_FACES = ["Laughing Fun Face.png", "Xtreme Happy.png", "Super Happy Joy.png", "Crazy Happy.png", "Toothy Grin.png", "Happy D Face.png"]
CROWD = [  # (avatar, x, y, rz, height, clip)
    ("pb_leo", -3.3, 1.0, 165, 1.28, "laugh"), ("pb_luna", -2.0, 1.55, 200, 1.26, "biglaugh"),
    ("pb_milo", -0.15, 1.25, 160, 1.3, "laugh"), ("pb_sunny", 2.15, 1.2, 200, 1.27, "biglaugh"),
    ("pb_rex", 3.8, 1.45, 170, 1.32, "clap"), ("dad", 5.1, 0.8, 195, 1.8, "laugh"),
    ("pb_mochi", -4.7, 2.3, 180, 1.25, "biglaugh"), ("pb_theo", 1.1, 2.5, 185, 1.3, "laugh"),
    ("aunt", 6.5, 2.1, 160, 1.76, "biglaugh"), ("pb_jay", -1.3, 3.0, 175, 1.29, "clap"),
]
crowd = []
for i, (av, x, y, rz, h, clip) in enumerate(CROWD):
    a = pb.spawn("Laugh%02d" % i, av, CHARS, height=h, faces=((LAUGH_FACES[i % len(LAUGH_FACES)], 1),))
    pb.place(a, 1, (x, y, 0.15 if y < 2.0 else 0.16), rz)
    pb.play(a, clip, 1, END, speed=rnd.uniform(0.9, 1.1), offset=rnd.uniform(0, 1.5))
    crowd.append(a)

HERO = Vector((1.0, 0.6, 0.15))
hero = pb.spawn("Hero", "pb_kai", CHARS, height=1.3, faces=(("I Am Not Amused.png", 1),))
pb.place(hero, 1, tuple(HERO), 180)
pb.play(hero, "idle", 1, END)
pb.add(hero, F(2.95), F(3.5), {"head.turn": 28}, ease=8)           # glances at the laughers, back to us on "me"
pb.add(hero, F(3.5), END, {"head.nod": -4}, ease=6)                 # chin up, unimpressed

for i, (av, xa, xb, y) in enumerate((("pb_nico", -14, 2, 4.6), ("pb_vex", 16, -2, 5.4), ("ben", -18, -6, 1.2))):
    w = pb.spawn("Walker%d" % i, av, CHARS, height=rnd.uniform(1.25, 1.75), faces=(("Friendly Smile.png", 1),))
    pb.walk(w, [(xa, y, 0.16), (xb, y, 0.16)], 1, speed_mps=1.3)
pb.bake()

# ---------------------------------------------------------------- cameras: PlotBlox pace (2 shots), Snx moves
T = HERO
c1 = mod_cam.drift_shot("C01_crowd", CAMS, 0.0, 3.0, (1.1, -6.2, 1.45), (0.5, 1.3, 1.2),
                        (0.9, -3.3, 1.38), (0.4, 1.3, 1.18), 0.0, -3.5, 60, 56, shake=0.22)   # +38% push, dutch creep
c2 = mod_cam.oner("C02_exceptme", CAMS, [
    (3.00, (T.x + 0.25, -2.9, 1.32), (T.x, T.y, 1.2), 0.0, 54),
    (3.50, (T.x + 0.2, -2.5, 1.3), (T.x, T.y, 1.2), -0.8, 53),
    (3.92, (T.x + 0.05, -1.25, 1.3), (T.x, T.y, 1.22), -2.5, 50),     # crash push-in on "me"
    (5.00, (T.x + 0.02, -1.08, 1.29), (T.x, T.y, 1.22), -4.0, 49),
], F(3.0), END, shake=0.22, interp='LINEAR')
sc.camera = c1
W.camera_check([(c1, 1, F(3.0)), (c2, F(3.0), END)])

W.finish_look(sc)
bpy.ops.wm.save_as_mainfile(filepath=OUT + "scene.blend")
W.scene_info(OUT, END)
print("SAVED scene", END)
