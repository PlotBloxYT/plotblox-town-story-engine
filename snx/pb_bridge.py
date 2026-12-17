# pb_bridge.py - PlotBlox engine <-> Snx style (runs inside Blender, imported by snx scene scripts).
#
# Puts OUR characters (assets/avatars_classic/<name>: real Roblox shirt/pants pictures, real Roblox hair and hats,
# the pb_* cast) into an Snx scene, standing on the Snx R6 rig (SoftGB Starter Blocky Rig), and lets them play
# ROBLOX'S OWN animations (assets/anims/r6.json via bounce/moves/rbxclip.py: laugh, biglaugh, cheer, clap, dance,
# wave, confused, whoa, point, walk, run, sit ...).
#
#   import pb_bridge as pb
#   kai = pb.spawn("Kai", "pb_kai", CHARS, height=1.3, faces=(("Laughing Fun Face.png", 1),))
#   pb.place(kai, 1, (x, y, z), rz_deg)                 # same as bd.place (rz 0 faces +y)
#   pb.play(kai, "laugh", 1, END, speed=1.0, offset=0.4) # Roblox clip on our joints, loops until f1
#   pb.add(kai, f0, f1, {"head.turn": 25}, ease=8)       # extra acting on top (our channel names, degrees)
#   pb.walk(kai, [(x0,y0,z),(x1,y1,z)], f0, speed_mps=1.3, clip="walk")
#
# mode="rbx" (default): our avatar's own joints are keyed from Roblox clips (exact Roblox motion, rigid R6 parts).
# mode="snx": our parts ride on the Snx rig bones instead, so mod_mocap clips (UAL / KayKit / CMU) drive them.
# Faces: any HD face file name (Roblox HD Faces folder) or one of ours (assets/generated/faces/<name>.png).
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.dirname(HERE)
for p in (os.path.join(ENGINE, "blender"), os.path.join(ENGINE, "bounce", "core"), os.path.join(ENGINE, "bounce", "moves")):
    if p not in sys.path:
        sys.path.insert(0, p)
import bpy
from mathutils import Matrix
import rbx_import
import anim as A          # joint_eulers / JOINT_ORDER: our channel -> joint euler conversion
import rbxclip
import bd

AVATARS = os.path.join(ENGINE, "assets", "avatars_classic")
OUR_FACES = os.path.join(ENGINE, "assets", "generated", "faces")
PART_BONE = {"Head": "Head", "Torso": "Uppertorso", "Left Arm": "Upperarm.L", "Right Arm": "Upperarm.R",
             "Left Leg": "Upperleg.L", "Right Leg": "Upperleg.R"}
_STATE = {}               # rig name -> dict(rig=our rig dict, mode, keys={joint: {frame: channels}})


def cast():
    """names you can spawn (folders in assets/avatars_classic)."""
    return sorted(d for d in os.listdir(AVATARS) if os.path.isfile(os.path.join(AVATARS, d, "avatar.json")))


def _face(f):
    if isinstance(f, str) and not os.path.isabs(f):
        ours = os.path.join(OUR_FACES, f if f.endswith(".png") else f + ".png")
        if os.path.isfile(ours) and not os.path.isfile(os.path.join(str(bd.FACES or ""), f)):
            return ours
    return f


def spawn(name, avatar, coll, height=1.3, faces=None, mode="rbx"):
    """our avatar on an Snx rig. Returns the Snx armature (use it with bd.place / mod_mocap like any Snx actor)."""
    adir = os.path.join(AVATARS, avatar)
    if not os.path.isfile(os.path.join(adir, "avatar.json")):
        raise SystemExit("PB: no character '%s' in %s (see pb_bridge.cast())" % (avatar, AVATARS))
    arm = bd.spawn_char(name, coll, height)                 # the Snx rig: ALL its own meshes get hidden (its head
    snx_parts = [o for o in arm.children_recursive if o.type == 'MESH']   # is bone-parented: it showed through ours)
    for c in bpy.data.collections:
        if arm.name in c.objects:
            snx_parts += [o for o in c.all_objects if o.type == 'MESH']
    for o in snx_parts:
        for path in ("hide_render", "hide_viewport"):     # the rig's head-type switch drives these: drop it
            try:
                o.driver_remove(path)
            except Exception:
                pass
        o.hide_render = o.hide_viewport = True
    s0 = tuple(arm.scale)
    arm.scale = (1, 1, 1)
    bpy.context.view_layer.update()
    rig = rbx_import.import_avatar(adir, name + "_pb")
    for o in list(rig["collection"].objects):               # move into the Snx collection of this actor
        arm.users_collection[0].objects.link(o)
        rig["collection"].objects.unlink(o)
    bpy.data.collections.remove(rig["collection"])
    root = rig["root"]
    root.parent = arm
    root.matrix_parent_inverse = Matrix()
    root.location = (0, 0, 0); root.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()
    if mode == "snx":                                        # parts follow the Snx bones (mocap clips)
        for part, ob in rig["parts"].items():
            mw = ob.matrix_world.copy()
            ob.parent = arm; ob.parent_type = 'BONE'; ob.parent_bone = PART_BONE.get(part, "Uppertorso")
            ob.matrix_world = mw
    for j in rig["joints"].values():
        j.rotation_mode = 'XYZ'
    for part, j in rig["joints"].items():
        j.rotation_mode = A.JOINT_ORDER.get(part, "XYZ")
    arm.scale = s0
    # face: rename our head texture node so the Snx face chain can swap faces on key words
    head = rig["parts"]["Head"]
    for slot in head.material_slots:
        for n in slot.material.node_tree.nodes:
            if n.type == 'TEX_IMAGE':
                n.name = "Face Texture"
        if faces:
            bd.face_chain(slot.material, tuple((_face(f), fr) for f, fr in faces), face_scale=1.0)
    for ob in rig["parts"].values():
        ob.visible_shadow = True
    _STATE[arm.name] = dict(rig=rig, mode=mode, keys={})
    return arm


def place(arm, frame, loc, rz):
    bd.place(arm, frame, loc, rz)


def _chan(arm, f):
    return _STATE[arm.name]["keys"].setdefault(f, {})


def _grid(f0, f1, step):
    """key frames on ONE shared grid (odd frames when step is 2). Before 2026-12-11 each clip/offset keyed from its
    own start frame: a clip starting on an even frame landed between another clip's keys, and bake() then wrote
    half-empty poses on alternating frames (a laugh that vanished on every other frame, legs snapping)."""
    a = f0 if (f0 - 1) % step == 0 else f0 + (step - (f0 - 1) % step)
    out = list(range(a, f1 + 1, step))
    return out or [a]


def play(arm, clip, f0, f1=None, speed=1.0, offset=0.0, weight=1.0, only=None, step=2):
    """Roblox clip on our joints from frame f0 (loops until f1 if given). only: groups like ["head","larm"]."""
    st = _STATE[arm.name]
    if st["mode"] != "rbx":
        raise SystemExit("PB: play() needs mode='rbx' (this actor follows the Snx rig bones)")
    d = rbxclip.data()[clip]
    L = max(1e-3, d["length"])
    loop = d.get("loop", True) or f1 is not None
    fps = bpy.context.scene.render.fps
    f1 = f1 if f1 is not None else f0 + int(round(L / speed * fps))
    for f in _grid(f0, f1, step):
        u = (f - f0) / fps * speed + offset
        u = (u % L) if loop else min(u, L)
        vals = rbxclip.pose_at(clip, u)
        ch = _chan(arm, f)
        for c, v in vals.items():
            if only and c.split(".")[0] not in only and c not in only:
                continue
            ch[c] = ch.get(c, 0.0) * (1 - weight) + v * weight
    return f1


def add(arm, f0, f1, offsets, ease=8, osc=None, step=2):
    """add channel offsets (degrees) over f0..f1, eased in/out; osc {channel: (amp, period_frames, phase)}."""
    for f in _grid(f0, f1, step):
        w = 1.0 if ease <= 0 else max(0.0, min(1.0, (f - f0) / ease, (f1 - f) / ease))
        w = w * w * (3 - 2 * w)
        ch = _chan(arm, f)
        for c, v in offsets.items():
            ch[c] = ch.get(c, 0.0) + v * w
        for c, (amp, per, ph) in (osc or {}).items():
            ch[c] = ch.get(c, 0.0) + amp * math.sin(2 * math.pi * (f - f0) / per + ph)


def walk(arm, path, f0, speed_mps=1.3, clip="walk", rz=None):
    """straight-line walk through path points at speed_mps (metres/s), Roblox walk clip matched to the speed."""
    from mathutils import Vector
    fps = bpy.context.scene.render.fps
    f = f0
    h = arm.scale[2] * 5.2                         # body height in metres
    for a, b in zip(path, path[1:]):
        a, b = Vector(a), Vector(b)
        d = (b - a).length
        n = max(1, int(round(d / speed_mps * fps)))
        yaw = math.degrees(math.atan2(-(b - a).x, (b - a).y)) if rz is None else rz
        bd.place(arm, f, tuple(a), yaw); bd.place(arm, f + n, tuple(b), yaw)
        f += n
    for fc in bd.FC(arm):
        if fc.data_path in ("location", "rotation_euler"):
            for k in fc.keyframe_points:
                k.interpolation = 'LINEAR'
    natural = 14.5 * h / 5.2                       # the Roblox walk clip at speed 1 covers ~14.5 studs/s
    play(arm, clip, f0, f, speed=max(0.4, speed_mps / natural * 1.1))
    return f


def bake():
    """write every keyed pose onto the joint empties (call once, after all play/add calls)."""
    for name, st in _STATE.items():
        if st["mode"] != "rbx" or not st["keys"]:
            continue
        joints = st["rig"]["joints"]
        for f in sorted(st["keys"]):
            p = {c: 0.0 for g in ("torso", "head", "larm", "rarm", "lleg", "rleg") for c in
                 ["%s.%s" % (g, k) for k in A.CHANNELS[g]]}
            p.update(st["keys"][f])
            for part, e in A.joint_eulers(p).items():
                j = joints.get(part)
                if j is not None:
                    j.rotation_euler = e
                    j.keyframe_insert("rotation_euler", frame=f)
