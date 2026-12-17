# pb_world.py - ready-made PlotBlox looks and places for Snx scenes (inside Blender).
#   import pb_world as W
#   W.sunny_day(ENV)                 warm front sun + sky (lighting fixed 2026-12-10: sun BEHIND the camera)
#   W.suburb_street(ENV, PROPS)      grass, road, sidewalks, houses, pines, fences, cars (summer, no snow)
#   W.finish_look(scene)             AgX Punchy, warm white balance, exposure (measured Snx day_warm look)
#   W.scene_info(OUT, END)           lets snx/run.py know the length (call at the end of a scene)
import json, math, colorsys, os
import bpy
from mathutils import Vector
import bd

DAY_SKY = "kloofendal_48d_partly_cloudy_puresky_2k.hdr"
NIGHT_SKY = "kloppenheim_02_2k.hdr"


def sunny_day(env, sun_dir=(0.35, 0.80, -0.50), energy=4.2, sky_rot=200):
    """sun_dir = the way the light TRAVELS. Keep its y the same sign as the camera->subject direction, so faces
    are lit (the first test had the sun behind the houses: every face in shade)."""
    bd.world(DAY_SKY, DAY_SKY, rot_deg=sky_rot, light_str=0.45, back_str=0.85, back_sat=1.5)
    sun = bpy.data.lights.new("Sun", 'SUN'); sun.energy = energy; sun.angle = math.radians(3.0); sun.color = (1.0, 0.80, 0.58)
    so = bd.link(bpy.data.objects.new("Sun", sun), env)
    so.rotation_euler = Vector(sun_dir).normalized().to_track_quat('-Z', 'Y').to_euler()
    return so


def night(env, moon_dir=(0.3, 0.8, -0.5)):
    bd.world(NIGHT_SKY, NIGHT_SKY, rot_deg=0, light_str=0.25, back_str=0.5, back_sat=1.2)
    m = bpy.data.lights.new("Moon", 'SUN'); m.energy = 0.6; m.color = (0.55, 0.62, 1.0); m.angle = math.radians(1.0)
    mo = bd.link(bpy.data.objects.new("Moon", m), env)
    mo.rotation_euler = Vector(moon_dir).normalized().to_track_quat('-Z', 'Y').to_euler()
    return mo


def suburb_street(env, props, x0=-70, x1=70):
    """north sidewalk y -0.25..2 (people stand here), road y -6.5..-0.45, houses at y ~16 (north) and ~-23 (south)."""
    import mod_town
    bd.add_snowcap = lambda *a, **k: None
    M_GRASS = bd.pbr("Grass", "Grass004", scale=3.0, tint=(0.9, 1.05, 0.55, 1))
    M_ASPH = bd.pbr("Asphalt", "Asphalt015", scale=3.0, tint=(0.35, 0.35, 0.38, 1))
    M_CONC = bd.pbr("Sidewalk", "Concrete012", scale=2.0)
    M_LINE = bd.flat("RoadLine", "#F2D04A", rough=0.6)
    bd.box("Road", env, x0, x1, -6.5, -0.45, -0.05, 0.0, M_ASPH)
    bd.box("CurbN", env, x0, x1, -0.45, -0.25, -0.05, 0.15, M_CONC)
    bd.box("WalkN", env, x0, x1, -0.25, 2.0, -0.05, 0.15, M_CONC)
    bd.box("LawnN", env, x0, x1, 2.0, 120, -0.05, 0.16, M_GRASS)
    bd.box("CurbS", env, x0, x1, -6.7, -6.5, -0.05, 0.15, M_CONC)
    bd.box("WalkS", env, x0, x1, -8.9, -6.7, -0.05, 0.15, M_CONC)
    bd.box("LawnS", env, x0, x1, -120, -8.9, -0.05, 0.16, M_GRASS)
    for i in range(int(x0 / 4), int(x1 / 4)):
        bd.box("Dash%d" % i, env, i * 4.0, i * 4.0 + 2.0, -3.55, -3.4, 0.0, 0.004, M_LINE)
    H = mod_town.houses(props)
    mod_town.trees_fences(env, H)
    cars = mod_town.cars(props)
    for o in [o for o in bpy.data.objects if o.name.startswith("Oak")]:     # bare winter oaks: not in summer
        bpy.data.objects.remove(o, do_unlink=True)
    for mn in ("Town_WindowLit", "Town_CarHead"):                          # daytime: glass, not lamps
        m = bpy.data.materials.get(mn)
        if m and m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED':
                    n.inputs["Emission Strength"].default_value = 0.0
                    if mn == "Town_WindowLit":
                        n.inputs["Base Color"].default_value = (0.03, 0.05, 0.09, 1); n.inputs["Roughness"].default_value = 0.12
    for m in bpy.data.materials:                                            # summer paint: stronger colour
        if m.name.startswith("Town_") and m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED' and not n.inputs["Base Color"].is_linked:
                    r, g, b, a_ = n.inputs["Base Color"].default_value
                    h, s, v = colorsys.rgb_to_hsv(r, g, b)
                    n.inputs["Base Color"].default_value = (*colorsys.hsv_to_rgb(h, min(1.0, s * 1.6), v), a_)
    m = bpy.data.materials.get("Town_PineNeedles")
    if m and m.node_tree:
        for n in m.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                n.inputs["Base Color"].default_value = (0.13, 0.32, 0.12, 1)
    return H, cars


def finish_look(sc, exposure=0.4, warm=7400, spp=16):
    bd.render_setup(spp=spp, motion_blur=False)
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Punchy'
    except Exception:
        pass
    sc.view_settings.exposure = exposure
    if hasattr(sc.view_settings, "use_white_balance"):     # higher = warmer here (7400 measured best on day shots)
        sc.view_settings.use_white_balance = True
        sc.view_settings.white_balance_temperature = warm


def camera_check(cams):
    """Snx camera check on every shot: [(cam, f0, f1)]. A FAIL must stop the render."""
    import mod_camqa
    bad = 0
    for cm, fa, fb in cams:
        try:
            mod_camqa.auto_fix_clearance(cm, fa, fb, min_clear=0.3)
        except Exception as e:
            print("autofix failed", e)
        iss, summ = mod_camqa.check_camera(cm, fa, fb, subjects=None, step=3)
        print("CAMQA", cm.name, "errors", summ.get("errors"), "warnings", summ.get("warnings"))
        for it in (iss or [])[:4]:
            if (it.get("severity") if isinstance(it, dict) else "") != "info":
                print("CAMQA  ", cm.name, str(it)[:220])
        bad += summ.get("errors", 0) or 0
    print("CAMQA TOTAL ERRORS", bad)
    return bad


def scene_info(out, end):
    json.dump({"end": int(end)}, open(os.path.join(out, "scene_info.json"), "w"))
