# Snx mode: the rendering guide

Snx mode draws a PlotBlox Short in a **realistic Blender town**: textured roads and houses, a real sky, and a camera
that keeps moving. The people are **our own cast** (real Roblox clothes and hair), moving with **Roblox's own
animations**, narrated by our voice, with our sounds and bouncy captions.

You don't have to type any of this yourself: ask Claude "make an Snx video about ...", and it follows this guide
(and the `plotblox-video` skill, section 8). This page explains what happens and why.

---

## 1. What you need (once)

**Already in this repo (nothing to download):**

| what | where | licence |
|---|---|---|
| Quaternius Universal Animation Library 1 + 2 (idle, talk, sit, phone, fold arms, walk, jog...) | `snx/assets/anims/quaternius_ual1`, `quaternius_ual2` | CC0 |
| KayKit Character Animations (walk, run, jump, cheer, sneak...) | `snx/assets/anims/kaykit` | CC0 |
| Roblox's own R6 animations (laugh, big laugh, clap, cheer, dance, wave, point...) | `assets/anims/r6.json` | from Roblox |
| Our cast: every character in `assets/avatars_classic` (including the `pb_` PlotBlox cast) | `assets/avatars_classic` | ours |
| The Snx style skills (camera, look, checks) | `snx/snx-style*` | MIT |

**Free downloads you get yourself** (we can't re-share them):

| what | where | needed? |
|---|---|---|
| Blender 4.2 or newer (we use 5.3) | https://www.blender.org/download/ | yes |
| FFmpeg | `winget install ffmpeg`, or https://ffmpeg.org | yes |
| **Roblox Starter Rigs** by SoftGB (type **0** as the price: it's free). Includes the "Roblox HD Faces" folder. | https://softgb.gumroad.com/l/robloxstarterrigs | yes (never re-share its files) |
| ambientCG textures, 2K-JPG: Asphalt015, Concrete012, Bricks075A, PavingStones138, WoodFloor041, PaintedPlaster017, Wallpaper001A, Fabric004, Grass004 (Snow006 for winter) | `https://ambientcg.com/view?id=<name>` | strongly recommended |
| Poly Haven skies, 2K HDR: `kloofendal_48d_partly_cloudy_puresky` (day), `kloppenheim_02` (night) | `https://polyhaven.com/a/<name>` | strongly recommended |
| Houses, trees, cars, mailbox (Sketchfab, **CC BY**: put the credit in your video description) | American House, 3 English Oak Set, Coniferous Forest Assets Pack, Generic passenger car pack, Home US Mailbox | optional (plain stand-in shapes are used without them) |

**Before you use any download:** list what's inside the zip. It should only contain pictures, models (.glb, .fbx,
.blend) and text files. Anything like .exe, .bat, .ps1 or .py is a red flag. Open .blend files with Blender's
auto-run scripts turned off (`--disable-autoexec`); all our commands already do this.

**Then tell the tools where your downloads are:** copy `snx/snx_config.example.json` to `snx/snx_config.json`
(this file stays on your PC: it's in `.gitignore`) and fill in:

```json
{
  "assets_dir":   "the folder where you unzipped the rig pack",
  "textures_dir": "the folder with the ambientCG texture folders",
  "hdri_dir":     "the folder with the .hdr skies",
  "blender":      "full path to blender.exe (if 'blender' alone doesn't start it)",
  "gpu": "auto", "fps": 60, "width": 1080, "height": 1920
}
```

Check it: `python -I snx/snx-style/scripts/setup_check.py snx/snx_config.json` prints FOUND or MISSING for every
item, with download links. (Pillow and numpy show as "missing" there only because `-I` hides your installed
packages; that's fine.)

---

## 2. Making a video, step by step

Each video is one folder: `snx/projects/<name>/` (also kept off GitHub).

```
python snx/run.py <name> new
python snx/run.py <name> voice "In this town, everybody's cracking up. Except me." --pause-before Except=1.0
python snx/run.py <name> build
python snx/run.py <name> stills --every 60            (or --frames 40,150,260: one still per shot)
python snx/run.py <name> frames --pct 50              (add --upto 5 to render only the first 5 seconds)
python snx/run.py <name> finish --hi cracking
python snx/run.py <name> look
```

| step | what it does | time on an RTX 3050 laptop |
|---|---|---|
| `new` | makes the folder and copies the example scene to `scene.py` | instant |
| `voice` | our Adam voice + the time of every word; `--pause-before WORD=SECONDS` adds a dramatic pause | ~20 s |
| `build` | Blender runs `scene.py`, saves `builds/scene.blend`, and runs the **camera check** | ~15 s |
| `stills` | a few half-size pictures in `stills/sheet.jpg`. **Look at them before rendering.** | ~20 s |
| `frames` | every frame (60 per second) into `frames/` | ~1.3 s per frame at 50 % (5 s of video = ~7 min) |
| `finish` | mixes voice + sounds, then Remotion adds captions, stickers and flashes → `out.mp4` | ~30 s |
| `look` | measures colour and brightness against the Snx targets | instant |

The very first render compiles the GPU code and takes ~4 extra minutes. After that it's fast.

**Full size:** `frames --pct 100 --profile final16nb` (16 samples, cleaner) once the half-size version looks right.

**Don't overload the PC:** run **one** Blender at a time for big scenes (two at most for small ones). Many copies at
once fill the memory, and Windows then grows its page file on the C: drive by many GB.

---

## 3. Writing `scene.py`

Start from `snx/scenes/scene_cracking.py`. The building blocks:

```python
import pb_bridge as pb, pb_world as W

W.sunny_day(ENV)                       # or W.night(ENV)
W.suburb_street(ENV, PROPS)            # road, sidewalks, grass, houses, pines, fences, cars

kai = pb.spawn("Hero", "pb_kai", CHARS, height=1.3, faces=(("I Am Not Amused.png", 1),))
pb.place(kai, 1, (1.0, 0.6, 0.15), 180)            # rz 180 = facing the usual camera side
pb.play(kai, "idle", 1, END)                         # a Roblox clip, looped until END
pb.add(kai, F(2.95), F(3.5), {"head.turn": 28}, ease=8)   # extra acting on top
pb.walk(walker, [(-14, 4.6, 0.16), (2, 4.6, 0.16)], 1, speed_mps=1.3)
pb.bake()                                            # once, after all play / add / walk

cam = mod_cam.drift_shot("C01", CAMS, 0.0, 3.0, start_pos, start_target, end_pos, end_target, 0.0, -3.5, 60, 56)
W.camera_check([(cam, 1, F(3.0))])
W.finish_look(sc)
...save the .blend...
W.scene_info(OUT, END)                               # always last
```

- **Who:** any folder name in `assets/avatars_classic` (`pb.cast()` lists them). Kids 1.25-1.35 m, adults 1.7-1.85 m.
- **Faces:** an HD face file name (`"Laughing Fun Face.png"`) or one of ours (`assets/generated/faces`). Change
  faces on story beats with `(("face_a.png", 1), ("face_b.png", F(3.5)))`. **One face per line**: switching faces
  back and forth looks glitchy.
- **Roblox clips** (`pb.play`): idle, walk, run, laugh, biglaugh, clap, cheer, dance, dance2, dance3, wave, hello,
  point, confused, relief, whoa, sit, chair, sleep, eat, drink, jump, fall, crouch, sadwalk, skip... Give each
  person in a crowd a random `offset` so they're not in sync.
- **Mocap clips** (UAL / KayKit, bundled): spawn with `mode="snx"` and use `mod_mocap.apply_clip(a, "idle_phone", f0, f1)`
  (also sit_talk, idle_folded, talk, yes, no, jog, run_scared, fall, getup...). Don't mix the two kinds on one person.
- **Avoid:** kids running faster than ~3 m/s, and the "sneak" clip (both look glitchy).

---

## 4. The rules that make it look good

**Light.** The sun must shine **from behind the camera onto the faces**. Our first test had the sun behind the
houses: every face was in shade and the picture looked grey and cold. `W.sunny_day` gets this right for the usual
camera side (camera at -y looking +y). Daytime windows are glass, not lamps. Targets (measured from the 20
most-viewed "In this town" Shorts): brightness 0.42, contrast 0.22, saturation 0.54, warm highlights. `look` checks.

**Camera.** It never stops: every shot is a slow, steady push-in (+16-40 %), sometimes with a 2-5° tilt creeping in.
A fast **crash push** (to ~1.2 m in 0.4 s) only on the story's key word, together with the face change. PlotBlox keeps
calm **3-4 s shots** (Snx itself cuts every 1.4 s). No blur effects. Aim close-ups at the head (target height =
body height - 0.1 m).

**Checks before rendering:**
1. `build` says **CAMQA TOTAL ERRORS 0**. A failed camera check means fix the camera, never "it's probably fine".
2. Look at the stills: faces readable on the key words, nobody cut in half, nothing through a wall or fence.
3. Realism: places look lived-in (furniture, clutter, curtains), food looks like food, the light isn't blown out.
4. Our PlotBlox rules: no back-of-head shots, people big enough, the picture shows what each line says.

**Sound.** `sound.json` in the project folder:
```json
{"bed": ["amb_suburb.wav", -16], "cues": [[2.92, "whoosh_1.wav", -9], [3.42, "whoosh_2.wav", -8]]}
```
All sounds come from `assets/sfx` (186 of them). A whoosh on each crash push. Sad or emotional stories need music
under them, not just ambience.

**Captions and stickers.** `finish --hi word1,word2` draws those words big and yellow. `stickers.json` and
`flashes.json` use the Remotion formats (see `remotion/src/Short.tsx`). Without Remotion installed, `finish` falls
back to plain one-word captions.

---

## 5. When something looks wrong

| problem | fix |
|---|---|
| Everything grey, faces dark | the sun is behind the people: flip `sun_dir` so its y matches the camera's look direction |
| A grin or second face showing through a character's face | the Snx rig's own head: `pb_bridge.spawn` hides it (it has drivers that switch it back on; we remove them) |
| Laughs flicker every other frame | update `pb_bridge.py` (fixed 2026-12-11: all clips key on one shared frame grid) |
| Grey boxes instead of houses or cars | the optional Sketchfab models are missing; set them as `"props"` in `snx_config.json` |
| `SNX MISSING: ...` lines in the build | a download isn't found; the line says what and where to get it |
| Google Drive says "download quota exceeded" | too many downloads today: copy the file to your own Drive and download the copy, or get it from the original site |
| C: drive filling up while rendering | too many Blender copies at once: run one at a time |

---

## 6. Credits

- Snx style skills: MIT (`snx/LICENSE-snx-style.txt`).
- Animations: Quaternius and Kay Lousberg (KayKit), CC0 (licence files next to them).
- Roblox Starter Rigs + HD Faces: SoftGB, free for videos, **not** included or re-shared here.
- Textures: ambientCG (CC0). Skies: Poly Haven (CC0). Sketchfab models: CC BY, credit each one in the description.
- Not affiliated with Roblox Corporation.
