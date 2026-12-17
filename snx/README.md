# snx/ - Snx mode

`snx-style`, `snx-style-camera-movement` and `snx-style-3d-bugs-check` are the **Snx style skills** (MIT, see
`LICENSE-snx-style.txt`), copied here unchanged. `pb_bridge.py`, `pb_world.py`, `run.py`, `look.py` and `scenes/`
connect them to this engine.

**How to use it: read [`GUIDE.md`](GUIDE.md)** (beginner-friendly, step by step). Claude follows
`.claude/skills/plotblox-video/SKILL.md` section 8.

`assets/anims/` ships the free CC0 animation packs (Quaternius UAL 1 + 2, KayKit Character Animations); the scripts find
them on their own (one small PlotBlox edit in `snx-style/scripts/snx_config.py`).

Not included (free downloads, keep their own licences): Roblox Starter Rigs + HD Faces by SoftGB (do not re-share),
ambientCG textures, Poly Haven skies, Sketchfab props. Copy `snx_config.example.json` to
`snx_config.json` and fill in where you unzipped them.
