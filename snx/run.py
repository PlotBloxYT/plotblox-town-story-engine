"""Snx mode for the PlotBlox engine: one project = one folder in snx/projects/<name>/.

    python snx/run.py <name> new                      make the folder from snx/scenes/template_scene.py
    python snx/run.py <name> voice "script" [--pause-before WORD=SECONDS ...]   Adam voice + word timings
    python snx/run.py <name> build                    run <name>/scene.py in Blender -> builds/scene.blend (+ camera check)
    python snx/run.py <name> stills [--every 85]      a few half-size stills -> stills/sheet.jpg (look before rendering!)
    python snx/run.py <name> frames [--pct 50] [--profile preview|final16nb]   every frame -> frames/f_####.jpg
    python snx/run.py <name> finish                   sounds + voice mix, Remotion captions/stickers -> out.mp4
    python snx/run.py <name> look                     measure the frames against the Snx day/night look numbers

Project files you write: scene.py (the Blender scene; copy snx/scenes/scene_cracking.py), sound.json (sound cues),
optional stickers.json. Paths come from snx/snx_config.json (gitignored: it holds this PC's download folders).
"""
import argparse, glob, json, os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.dirname(HERE)
SCRIPTS = os.path.join(HERE, "snx-style", "scripts")
CFG = os.path.join(HERE, "snx_config.json")
sys.path.insert(0, ENGINE)


def blender():
    try:
        import settings
        return settings.blender_exe()
    except Exception:
        return json.load(open(CFG)).get("blender") or "blender"


def run_blender(args, quiet=True):
    env = dict(os.environ, SNX_CONFIG=CFG, SNX_HOME=HERE)
    r = subprocess.run([blender(), "-b", "--disable-autoexec"] + args, env=env, capture_output=True, text=True,
                       encoding="utf8", errors="replace")
    keep = ("SNX MISSING", "CAMQA", "camqa", "INTERSECT", "Traceback", "Error", "SAVED", "PB:")
    for line in (r.stdout + r.stderr).splitlines():
        if not quiet or any(k in line for k in keep):
            print(line)
    if r.returncode:
        sys.exit("Blender stopped with an error (see above)")
    return r


def sheet(src, frames, out, w=360):
    from PIL import Image
    ims = [Image.open(os.path.join(src, "f_%04d.jpg" % f)) for f in frames if os.path.exists(os.path.join(src, "f_%04d.jpg" % f))]
    if not ims:
        return
    W, H = ims[0].size
    s = Image.new("RGB", (W * len(ims), H))
    for i, im in enumerate(ims):
        s.paste(im, (i * W, 0))
    s.thumbnail((w * len(ims), w * 2)); s.save(out)
    print("sheet ->", out)


def mix(p, dur):
    """voice + sound cues -> audio/final_audio.wav. sound.json: {"bed": [file, dB], "cues": [[t, file, dB], ...]}"""
    os.makedirs(os.path.join(p, "audio"), exist_ok=True)
    snd = json.load(open(os.path.join(p, "sound.json"))) if os.path.exists(os.path.join(p, "sound.json")) else {}
    sfx = lambda f: f if os.path.isabs(f) else os.path.join(ENGINE, "assets", "sfx", f)
    ins, flt, n = ["-i", os.path.join(p, "voice.wav")], ["[0]volume=0dB[v0]"], 1
    labels = ["[v0]"]
    if snd.get("bed"):
        f, db = snd["bed"]
        ins += ["-stream_loop", "-1", "-i", sfx(f)]
        flt.append("[%d]atrim=0:%.3f,volume=%sdB,afade=t=in:d=0.3,afade=t=out:st=%.3f:d=0.4[b]" % (n, dur, db, max(0, dur - 0.4)))
        labels.append("[b]"); n += 1
    for i, (t, f, db) in enumerate(snd.get("cues", [])):
        ins += ["-i", sfx(f)]
        ms = int(t * 1000)
        flt.append("[%d]volume=%sdB,adelay=%d|%d[c%d]" % (n, db, ms, ms, i))
        labels.append("[c%d]" % i); n += 1
    flt.append("%samix=inputs=%d:normalize=0:duration=longest,atrim=0:%.3f,alimiter=limit=0.95[o]" % ("".join(labels), len(labels), dur))
    out = os.path.join(p, "audio", "final_audio.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + ins + ["-filter_complex", ";".join(flt), "-map", "[o]", "-ar", "48000", out], check=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name"); ap.add_argument("step")
    ap.add_argument("text", nargs="?")
    ap.add_argument("--pause-before", nargs="*", default=[])
    ap.add_argument("--every", type=int, default=85)
    ap.add_argument("--upto", type=float, default=0, help="frames: render only the first N seconds")
    ap.add_argument("--frames", default="", help="stills: comma frame list (e.g. the middle of every shot)")
    ap.add_argument("--pct", type=int, default=50)
    ap.add_argument("--profile", default="preview")
    ap.add_argument("--hi", default="", help="comma words drawn big and yellow in the captions")
    a = ap.parse_args()
    p = os.path.join(HERE, "projects", a.name)
    os.makedirs(p, exist_ok=True)
    blend = os.path.join(p, "builds", "scene.blend")

    if a.step == "new":
        src = os.path.join(HERE, "scenes", "scene_cracking.py")
        if not os.path.exists(os.path.join(p, "scene.py")):
            shutil.copy(src, os.path.join(p, "scene.py"))
        print("project ->", p, "(edit scene.py)")
    elif a.step == "voice":
        vd = os.path.join(p, "voice"); os.makedirs(os.path.join(vd, "audio"), exist_ok=True)
        open(os.path.join(vd, "script.txt"), "w", encoding="utf8").write(a.text)
        subprocess.run([sys.executable, os.path.join(ENGINE, "audio_tools", "make_voice.py"), vd], check=True)
        subprocess.run([sys.executable, os.path.join(ENGINE, "bounce", "tools", "vo_prep.py"), vd, os.path.join(vd, "script.txt"), "600"], check=True)
        tm = json.load(open(os.path.join(vd, "timings.json")))
        pauses = {k.lower(): float(v) for k, v in (x.split("=") for x in a.pause_before)}
        # cut the voice into pieces at the pause words, add the gaps, and shift the word times to match
        cuts, shift, segs, words = [], 0.15, [], []
        start = 0.0
        for w, (t0, t1) in zip(tm["words"], tm["times"]):
            key = w.strip(".,!?\"'").lower()
            if key in pauses and t0 > start:
                segs.append((start, t0, shift)); shift += pauses[key]; start = t0
            words.append({"word": w.strip(".,!?\"'"), "start": round(t0 + shift, 3), "end": round(t1 + shift, 3)})
        segs.append((start, tm["duration"], shift))
        flt, lab = [], []
        for i, (s0, s1, sh) in enumerate(segs):
            flt.append("[0]atrim=%.3f:%.3f,asetpts=PTS-STARTPTS,adelay=%d|%d[s%d]" % (s0, s1, int((s0 + sh) * 1000), int((s0 + sh) * 1000), i))
            lab.append("[s%d]" % i)
        dur = segs[-1][1] + segs[-1][2] + 1.2
        flt.append("%samix=inputs=%d:normalize=0,apad=whole_dur=%.3f[o]" % ("".join(lab), len(lab), dur))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(vd, "audio", "vo.wav"), "-filter_complex", ";".join(flt),
                        "-map", "[o]", os.path.join(p, "voice.wav")], check=True)
        json.dump(words, open(os.path.join(p, "timeline_words.json"), "w"), indent=1)
        print("voice -> voice.wav (%.2f s)" % dur)
        for w in words:
            print("  %6.2f  %s" % (w["start"], w["word"]))
    elif a.step == "build":
        os.environ["SNX_PROJECT"] = p
        run_blender(["-P", os.path.join(SCRIPTS, "build_scene.py"), "--", os.path.join(p, "scene.py"), os.path.join(p, "builds")])
    elif a.step == "stills":
        out = os.path.join(p, "stills")
        if os.path.isdir(out):
            shutil.rmtree(out)
        end = scene_end(p)
        fs = [int(x) for x in a.frames.split(",")] if a.frames else list(range(max(1, a.every // 2), end + 1, a.every))
        for f in fs:                                   # any frame list (e.g. one per shot), not only an even step
            run_blender([blend, "-P", os.path.join(SCRIPTS, "render_frames.py"), "--", str(f), str(f), "1", out, "preview", "50"])
        sheet(out, fs, os.path.join(out, "sheet.jpg"))
    elif a.step == "frames":
        last = scene_end(p) if not a.upto else min(scene_end(p), int(round(a.upto * json.load(open(CFG)).get("fps", 60))))
        run_blender([blend, "-P", os.path.join(SCRIPTS, "render_frames.py"), "--", "1", str(last), "1",
                     os.path.join(p, "frames"), a.profile, str(a.pct)])
        print("frames ->", os.path.join(p, "frames"))
    elif a.step == "finish":
        from PIL import Image
        fr = sorted(glob.glob(os.path.join(p, "frames", "f_*.jpg")))
        if not fr:
            sys.exit("no frames yet: run the frames step")
        W, H = Image.open(fr[0]).size
        fps = json.load(open(CFG)).get("fps", 60)
        dur = len(fr) / fps
        mix(p, dur)
        hi = {w.strip().lower() for w in a.hi.split(",") if w.strip()}
        words = json.load(open(os.path.join(p, "timeline_words.json")))
        caps = []
        words = [w for w in words if w["start"] < dur - 0.1]      # a partial render: only the words it covers
        for i, w in enumerate(words):
            t1 = words[i + 1]["start"] if i + 1 < len(words) else min(dur, w["end"] + 0.9)
            text = w["word"].lower()
            caps.append([w["start"], min(t1, w["start"] + 0.9), text.upper() if text in hi else text, "word_hi" if text in hi else "word"])
        stickers = json.load(open(os.path.join(p, "stickers.json"))) if os.path.exists(os.path.join(p, "stickers.json")) else []
        flashes = json.load(open(os.path.join(p, "flashes.json"))) if os.path.exists(os.path.join(p, "flashes.json")) else []
        os.makedirs(os.path.join(p, "_rm"), exist_ok=True)
        shutil.copy(os.path.join(ENGINE, "assets", "fonts", "Fredoka-var.ttf"), os.path.join(p, "_rm", "Fredoka.ttf"))
        props = dict(fps=fps, width=W, height=H, frames=len(fr), captions=caps, stickers=stickers, flashes=flashes,
                     audio="audio/final_audio.wav", font="_rm/Fredoka.ttf", frame_fmt="frames/f_{n}.jpg")
        pp = os.path.join(p, "remotion_props.json")
        json.dump(props, open(pp, "w", encoding="utf8"))
        rdir = os.path.join(ENGINE, "remotion")
        exe = os.path.join(rdir, "node_modules", ".bin", "remotion.CMD" if os.name == "nt" else "remotion")
        out = os.path.join(p, "out.mp4")
        if os.path.exists(exe):
            subprocess.run([exe, "render", "src/index.ts", "Short", out, "--props=" + pp, "--public-dir=" + p, "--log=error",
                            "--crf", "18"], cwd=rdir, check=True, shell=(os.name == "nt"))
        else:                                             # no Remotion: the Snx one-word caption burner
            env = dict(os.environ, SNX_CONFIG=CFG)
            seg = os.path.join(p, "seg.mp4")
            subprocess.run([sys.executable, os.path.join(SCRIPTS, "assemble_seg.py"), seg, "1", str(len(fr)),
                            os.path.join(p, "timeline_words.json"), os.path.join(p, "frames")], check=True, env=env)
            subprocess.run([sys.executable, os.path.join(SCRIPTS, "assemble_seg.py"), "--join", out,
                            os.path.join(p, "audio", "final_audio.wav"), "1", seg], check=True, env=env)
        print("done ->", out)
    elif a.step == "look":
        subprocess.run([sys.executable, os.path.join(HERE, "look.py")] + fr_sample(p), check=True)
    else:
        sys.exit("unknown step: " + a.step)


def scene_end(p):
    info = os.path.join(p, "builds", "scene_info.json")
    if not os.path.exists(info):
        sys.exit("build the scene first (run.py <name> build)")
    return int(json.load(open(info))["end"])


def fr_sample(p):
    fr = sorted(glob.glob(os.path.join(p, "frames", "f_*.jpg"))) or sorted(glob.glob(os.path.join(p, "stills", "f_*.jpg")))
    return fr[:: max(1, len(fr) // 4)]


if __name__ == "__main__":
    main()
