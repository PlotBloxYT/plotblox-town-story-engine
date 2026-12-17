---
name: plotblox-video
description: The PlotBlox channel's own way of making "In this town, everybody's ___. Except me." Roblox-style story Shorts, start to finish - script, staging, our Adam voice, calm 3-4 s cuts, steady characters, a busy town, a signature sound per story, and the upload pack (titles, description, thumbnail, pinned comment). Use this INSTEAD of the default rules whenever the user asks for a video, a script, ideas, "a PlotBlox video", "the next one", or to render / upload one. It overrides make-town-video and town-story-scripts where they disagree.
---

# PlotBlox videos (our house style)

This is our version of the engine's two default skills. Use them for the mechanics (commands, plan.json format,
checks), but wherever this file says something different, **this file wins**. These rules came from the user's own
feedback on real videos; don't drift back to the defaults.

Channel: **PlotBlox** (YouTube Shorts). First published video: "Everybody's Cracking". Its files are in
`examples/cracking/` (script, notes, make_plan.py, plan.json, voice samples): the reference example for everything
below. Copy its patterns. Read `my-notes/what-works.md` first; real results there beat this file.

**Two ways to make the pictures:** the PlotBlox engine (`make_video.py`, Riverview City sets, plan.json), or
**Snx mode** (section 8: real textures, sky and camera grammar from the Snx style skills, with our cast, Roblox
animations, voice, sounds and Remotion finish). Ask which look the user wants if it isn't clear.

## 1. The format

- **Rule line:** "In this town, everybody's [double-meaning word]. Except me." Sentence 1, under 12 words.
- **The double meaning is the whole joke.** The word sounds like one thing (cracking, blowing up, caught with it)
  and turns out to be something innocent and silly. Hide the real meaning until the last ~5 seconds: only faces
  straining, the signature sound, dust/sparkles and shocked people. Never show the object before the reveal.
- **Ending:** the reveal + "In this town, we [real meaning]. What did you think?" (or a callback just as short).
  Hard stop on the last word.
- **Shape:** family examples (Dad, Mom, Grandma) -> the town (mayor, mailman) -> me failing -> the bully laughs,
  best friend doubts -> I train at night with week-by-week progress -> the official contest -> others go, the
  mayor seems unbeatable -> my turn, town goes quiet -> I win big -> reveal.
- Not every story is a "huss huss" story. Use the huss trend (huss_swap) **only** when the story is about it.
- Kid-safe, original names, no real brands or creators. Don't promise view counts.

## 1b. The narrator's tone (user rule 2026-12-08)

- **Playful, sarcastic, brutally witty**, like a friend teasing everyone over dinner.
- **Roast choices, logic and habits**, never appearance, health or background ("the earthquake alarm is
  basically a doorbell", "lost a race to a shopping cart", "glows like a phone at two percent").
- **Sharp analogies that escalate** through the video (each one a bit bigger/sillier than the last).
- **Punchy final line** that lands the reveal and throws it back at the viewer ("And you thought what, exactly?").
- Keep each joke to one short sentence right after the line it teases; cut the weakest ones to stay near 60 s.
- Reference script: `scripts/10_behind_the_curtains.md`.

## 2. The numbers (for our fast Adam voice)

| thing | ours | (default said) |
|---|---|---|
| length | ~60 s | 90 s |
| words | 250-260 (count them) | 260 for 60 s |
| shot length | **one shot every 3-4 s**, plan `"max_shot": 4.0` | every ~1 s |
| shots in 60 s | ~18-22 | 55 |

"Everybody's Cracking": 257 words -> 60.4 s. A tighter script with short sentences ran ~47 s at 251 words, so
check the real length after `voice` and adjust.

## 3. The signature sound (every story gets its own)

- Pick one sound that matches the double meaning and say it as a three-beat refrain: "Crack. Crack. Crack.",
  "Crunch. Crunch. Crunch." Use the refrain 3-4 times: early (the world), training, and the climax.
- Each word of the refrain fires a real sound effect (`"do": "sfx"` on that word). Use or synthesize our own sound
  (`assets/sfx/crack_*.wav`, `crunch_*.wav`, `crack_big_*.wav`; new ones go in `assets/sfx_user/`). Never reuse
  another video's signature sound.
- Write it into the script file header: `signature sound: "X. X. X." with our own X sound`.

## 4. Staging rules (apply to every plan)

Put these at the top level of plan.json:

```
"alive_deg": 0.4,      steady: tiny idle sway only (clean animations)
"max_shot": 4.0        calm cuts
```

- **Steady characters.** Poses are held (`"keep": true`). No hops, no wobbling, no arm-waving crowd loops. A
  crowd reacts once (a face, one pose) and holds it.
- **Real actions that match the line.** If the line says the mailbag flew, Mr. Fogg throws it (`throw` verb with a
  prop path). Prefer a real verb over a face change every time.
- **The town is never empty.** Busy places get extras (`life` about `[3, 2]`) plus set dressing props: bleachers,
  swing_set, bike, skateboard, and a bus going down the street in town/outside shots.
- **Hook:** frame 1 moves (someone runs in, a crowd follows, the sound hits on the rule word).
- Build the plan with a small `make_plan.py` in the clip folder, like `examples/cracking/make_plan.py`: its
  `W(text, word)` helper finds word indices so "at" times are never miscounted, and helpers like `crack()` keep the
  signature action consistent. Re-run it after any script change.
- Everything else (PICTURE, BACK, BLOCK, TINY... checks) is as in `bounce/STORY_PIPELINE.md`: fix to 0 problems.

## 4b. Animation guide: which animation, when (user rule 2026-12-08: "clean animations")

**Clean = few moves, each one clear, each one held.** One action per person per line, on the word that names it.

| the line is about... | play this | timing |
|---|---|---|
| arriving, going somewhere | `walk` (calm) / `run` (hurry, hook) with `"to"` a named spot | start on w0 or the verb word; arrive before the next action |
| eating, drinking | `hold` the item + `eat` (one bite = 0.6 s) | bite on the food word |
| happy news, winning | `cheer` (loop, 1-1.5 s) or `fist_up` | on the win word, then `face` happy and hold |
| a crowd approves, applause | `clap` (loop, until end of line) | only the people near the hero; others just smile |
| a party, music, celebrating | `dance` (loop) | max 2 dancers in frame, never the whole crowd |
| something funny | `laugh` (loop, 1 s) + `face` laugh | the person who finds it funny, not everyone |
| surprise, shock | `shock` verb + `face` shock | at most twice per video; hold 1 s |
| fear | `scared` + `face` scared | hold it, don't loop |
| respect, thanks, the end of a show | `bow` / `salute` | one-shot, then neutral |
| thinking, deciding | `pose` think / `look_down` | held, slow |
| anger, a fight | `punch` / `pose` arms_crossed + `face` angry | one hit, no flailing |
| pointing at the thing | `point` with `xy` | on the thing's word |
| giving, throwing, falling | `give`, `throw`, `fall` | the real verb, never a face swap |
| nothing happens to this person | nothing: idle breathing (`alive_deg` 0.4) | don't fill silence with gestures |

Rules that keep it clean:
- `"alive_deg": 0.4` at the top of the plan (steady idle). Held poses use `"keep": true`.
- Leave 0.4 s or more between two actions of the same person; never start a pose while they walk.
- Background people (`life`) walk or stand; they never loop gestures. One reaction from a crowd, held.
- The face changes WITH the body move (same word), not on every word. Default face = personality (smug, happy).
- Loops (clap, cheer, dance, laugh) end with `"until"`; they return to neutral by themselves.
- After `proof`, look for arms through bodies or held items. Fix by turning the person 20-30 degrees.

### Roblox's own animations (2026-12-09, `moves/rbxclip.py`)

Put `"anim_style": "roblox"` at the top of every new plan. Then walk and run use Roblox's real walk/run cycle
(speed matched to how fast the character moves, faded out before the stop so feet stay planted), and wave,
cheer, laugh, dance (each dancer gets one of Roblox's 3 dances), clap use Roblox's clips. Any of the 33 clips
plays with `{"who": "kai", "do": "anim", "clip": "confused", "at": "w3", "until": "w6"}`:
idle look walk jump fall sit wave point cheer laugh dance dance2 dance3 climb hold slash lunge confused relief
whoa clap biglaugh hello skip takel run sneak crouch sadwalk chair sleep eat drink. `"only": ["rarm"]` limits a
clip to some limbs (wave while walking). Gestures drive only head, arms and torso turn (our planted feet stay);
dances and skips move the legs and shuffle the feet like in Roblox (animcheck reports it: that one is expected).
Keep our own verbs where they do something a clip can't: eat with a held item, point at a spot, throw, fall,
sit on a named seat, shock.

### Remotion finishing (2026-12-09, `remotion/`)

`preview` and `final` now hand the 2D layer to Remotion automatically: one-word captions that spring in,
stickers that pop and wobble, the top banner sliding down, flashes, highlighted words, and the audio, over
Blender's graded frames. Blender still draws all the 3D. Redo only the 2D layer (seconds, no Blender):
`python bounce/tools/story_render.py bounce/clips/<slug> --only-post --remotion --fast-encode`.
Setup once (npm on this PC is damaged, so use pnpm through corepack):
`cd remotion` then `corepack pnpm@9.15.0 install --config.node-linker=hoisted`.

### Key poses first (from the animate-roblox-characters skill, 2026-12-09)

Before writing a line's actions, name its key poses, then place each one on a word:
- **One-shot actions** (throw, punch, jump, bite, shock): anticipation (small wind-up 0.2-0.4 s before) ->
  action/impact (on the word) -> follow-through (overshoot) -> recovery (back to neutral or a held pose).
- **Walks and runs:** contact -> down -> passing -> up (the engine's gait does this; you choose where it starts
  and where it stops: stop on a planted pose, never mid-stride).
- Plan the weight: which foot carries the body, where the hips are. A pose leaning with no foot under it is wrong.

**Common AI animation mistakes (check every line against these):** robotic timing (everything the same speed);
foot sliding (feet move while the body stands); floating or off-balance poses; stiff, perfectly symmetric poses
(make one arm lead); a loop that hitches at its end; head, arms and body starting and stopping on the same frame
(offset them a little); motion too small to read on a phone (Roblox style is bold); props flying off the hand.

### Question your own animation, then look (every video, before preview)

Run `python make_video.py animcheck <slug>`. It answers these questions from the plan (ok / NO), then renders a
still in Blender at the peak of every action -> `<clip>/animproof.jpg` (~20 s):
idle calm? shock at most twice? every loop has an until? 0.4 s between one person's actions? nobody gestures
while walking? at most 3 people looping? every line has a real action?
It also checks **feet stay planted**: a foot on the floor may drift at most 0.12 studs (estimated from the
built scenes; idle sway alone drifts ~0.1). Spinning in place to face someone and stopping a run with a lean are
the usual causes: turn people a smaller angle, start the turn with a step, or stop the run earlier.
It renders the same moments twice: `animproof.jpg` (the video camera) and `animproof_side.jpg` (a side view of
whoever acts most in each line). The side view shows what the front hides: arms through bodies, leaning with no
foot under the weight, props sticking out of the back.
Then LOOK at the stills and answer out loud for each one: does it show the action the line names? Are arms clear
of the body? Is the face to the camera (not the back of the head)? Is the held item in the hand, not floating?
Fix every NO in make_plan.py, rerun `animcheck` until it is all ok and the stills look right. Only then `preview`.
(First run on two_bites found: two bites 0.25 s apart, Jax eating with his back to the camera, pizza floating.)

## 4c. Places (sets): pick, then build new ones

Built-in: school_front, school_hall, cafeteria, bedroom, park, playground, driveway, dining_room, doctor_office,
north_pole, maze_*, **main_street** (shops, cars), **town_square** (town hall, clock tower, fountain, market;
spots `podium`, `town_hall_steps`, `fountain`, `market`). Every story needs a place that fits the line; when none
fits, BUILD a new one in `bounce/render/setlib/<name>.py` + `.json` (copy `town_square.py`: a Batch of boxes for
buildings, `K.text` for signs, `K.place` for lamps/benches with `occ=True`, houses far back at 60-80 studs, they are
huge). Add its named spots in `core/setinfo.py` SET_MARKS and its words in `core/picture_words.json`, then run
`proof` on a one-line test clip before using it. Ideas waiting: beach, hospital, mall, gym, bus, police station.

## 4c-1. Our town: RIVERVIEW CITY (user 2026-12-09: "this is the town we are going to use for our videos now")

Every story happens in Riverview City ("Live · Explore · Survive"). Map: `assets/world/riverview_city_map.webp`.
Say the real names in scripts and signs ("Riverview High", "Sunset Diner", "Lakeside Park").

| Riverview place | district | engine set today | status |
|---|---|---|---|
| Riverview Town Hall + Central Plaza (fountain) | downtown | `town_square` (sign RIVERVIEW TOWN HALL) | ready |
| Riverview High School (+ courts) | education | `school_front`, `school_hall`, `cafeteria` (sign RIVERVIEW HIGH SCHOOL) | ready |
| Lakeside Park (lake, bridge, gazebo) | green | `park`, `playground` | ready (no lake yet) |
| Homes / Maplewood street | residential | `driveway`, `bedroom`, `dining_room` | ready |
| Main shopping street | downtown | `main_street` (pizza, donuts, bakery...) | ready |
| Riverview General Hospital | emergency | `doctor_office` (inside only) | outside to build |
| Riverview Police Department, Fire Station 01 | emergency | none | to build |
| Grand Central Mall, Starlight Cinema, Sunset Diner, FreshMart | downtown | none | to build |
| First National Bank, Grand Riverview Hotel, Bus Station | downtown | none | to build |
| Riverview Sports Complex (stadium, track) | education | `park` + bleachers | to build |
| Maplewood Apartments | residential | none | to build |
| Blackwood Mansion (spooky), Radio Tower, NovaTech Tower (sci-fi) | outskirts | none | to build |
| City Entrance, Highway, river + waterfall | outskirts | none | to build |

New places are built as sets in `bounce/render/setlib/<name>.py` (see 4c), named `rv_<place>` (e.g. `rv_diner`).
Night look = the map's look (lit windows, street lamps). Keep the same names, colours and signs every time.

## 4c-2. The new PlotBlox cast (user's design sheet, 2026-12-08)

Modern Roblox-player look: messy hair, baggy jeans, hoodies, headphones, white sneakers. Use these for new videos
instead of the old default kids. **Status: all 15 built (2026-12-08)** as `pb_<name>` (cast names: `"kai": "pb_kai"` etc.). Clothes are our own
painted templates (`tools/paint_cast.py`, `assets/clothes_pb/`); hair is borrowed from the bundled cast because
no ROBLOX_API_KEY is set. Lineup: `../PlotBlox Videos/plotblox_cast_lineup.png`. Every character has their own hair (13 bundled hair pieces, dyed per character in `tools/paint_cast.py` HAIR: white Frost, dark-red Blaze, brown Milo/Leo/Theo); Ace and Blaze wear sunglasses, Rex round glasses. Still missing without a ROBLOX_API_KEY: face masks, headphones, Mochi's cat. Rebuild: `python tools/paint_cast.py`.
Rules: no real brand logos (the sheet's swoosh hoodie becomes a plain one); keep faces free (glasses and masks
as `face_extras` or a removable accessory only when the story allows); each main character keeps one signature piece.

| name | look (signature piece in bold) | personality / default face | good roles | built? |
|---|---|---|---|---|
| **Kai** `pb_kai` | black messy hair, **black zip hoodie**, dark ripped baggy jeans, white sneakers | calm smile (`happy`) | the hero ("me"), everyday kid | yes |
| **Frost** `pb_frost` | white spiky hair, **black face mask** + headphones, white graphic hoodie, black jeans with a white star | cool, quiet (`smug`) | mysterious rival, the cool kid | yes |
| **Ace** `pb_ace` | black hair, **black sunglasses + silver cross chain**, black tee, grey baggy jeans | confident (`grin`) | show-off, champion to beat | yes |
| **Milo** `pb_milo` | brown fluffy hair, **cream striped sweater**, light-blue baggy jeans | friendly, soft (`happy`) | best friend, nice neighbour | yes |
| **Rex** `pb_rex` | black hair + glasses, **white headphones, varsity jacket with an "R"**, black jeans | serious (`neutral`) | smart kid, team captain | yes |
| **Blaze** `pb_blaze` | red-black spiky hair, red shades, **black hoodie with red flames**, flame jeans, red shoes | hot-headed (`angry`) | the bully, villain | yes |
| **Nico** `pb_nico` | black messy hair, **plain white sweatshirt with a small star**, grey jeans | shy (`blank`) | quiet kid, the one nobody notices | yes |
| **Mochi** `pb_mochi` | black hair, **white cat on the head**, black-white striped shirt, cat-pocket overalls | cute, curious (`joy`) | the funny sidekick, pet lover | yes |
| **Jay** `pb_jay` | black messy hair, **blue headphones round the neck**, navy hoodie, grey jeans | big grin (`grin`) | gamer, hype friend | yes |
| **Leo R.** `pb_leo` | brown hair, **red jacket over white tee**, black jeans | cheerful (`joy`) | big brother, sports kid | yes |
| **Shade** `pb_shade` | black hair, **black face mask + sling bag**, all black cargo pants | silent (`sus`) | the stranger, ninja, spy | yes |
| **Luna** `pb_luna` | long black hair, **white headphones, purple shades**, white crop sweater with a star, white jeans + chain | cool girl (`smug`) | the popular girl, best friend | yes |
| **Theo B.** `pb_theo` | black messy hair, **beige jacket over white tee**, dark jeans | thoughtful (`neutral`) | the nice older kid, teacher's pet | yes |
| **Vex** `pb_vex` | long black hair, **black cap**, black jacket with white flames, chain jeans | edgy (`evil`) | troublemaker, rebel | yes |
| **Sunny** `pb_sunny` | blond hair, **sunglasses on the head, blue flower shirt**, denim shorts | goofy, happy (`laugh`) | beach/summer stories, the joker | yes |

Use them like this: 1 hero (Kai) + 1-2 partners per video (Milo, Luna, Jay), a rival when the story has one (Blaze
or Ace). Don't put more than 4 new faces in one video. Names here are the cast names in `plan.json` once built.

## 4d. Speed (2026-12-08)

- `proof` (15 s) and `animcheck` (~20 s) before every `preview`; fix all camera and animation problems in one pass.
- `preview` is now 360x640, 4 samples, quick MP4; `post` steps run on all CPU cores.
- After a fix, redraw only the changed beats:
  `python bounce/tools/story_render.py bounce/clips/<slug> --segs 2,3 --res 360x640 --samples 4 --fast-encode`.
- Render with 2 Blender copies at once (`--jobs 2`): 4 was twice as slow on this laptop.
- One new chat per video.

## 5. Voice (fixed: don't change it)

Our narrator is Kokoro `am_adam`, pitched up. It is already in `settings.json`:
provider kokoro, speed 1.12, pitch 1.35, pitch_mode "smooth", pitch_after 1.0, tone "soft"
(user 2026-12-09 picked demo `../PlotBlox Videos/voice_demos/1_pitch_x1.35_childish.mp3`: the old x1.3 then x1.15
= x1.5 with the "clean" tone "hurt ears"; keep it childish but never above x1.35, and keep the "soft" tone).
Also "make the video a bit slow": at 1.12 a 60 s video is ~240-250 words; keep 3-4 s shots.
Don't switch to edge/Andrew or the old "trend" tone unless the user asks. Reference sample:
`examples/cracking/voice_plotblox.mp3` (the raw voice before the tweaks: `voice_raw.mp3`).
If `settings.json` is missing these values (an older setup), put them in. The free offline Kokoro voice downloads
once with `python setup_check.py --kokoro`.
Claude can't hear: always ask the user to listen before uploading.

**Swap a voice without re-rendering (user 2026-12-08: "don't re render, just change the voice over"):**
`python audio_tools/revoice.py <clip>` records each line of `<clip>/lines.json` in the new voice (default: our
original pitched-down Andrew, +10 %, x0.82) and fits it into the old line timings (slow-down capped at 15 %), then
`cd <clip> && MUSIC_DB=21 python ../../../audio_tools/mix.py <secs>` and mux `audio/final_audio.wav` onto the
finished video with `ffmpeg -map 0:v -map 1:a -c:v copy`, then `end_card.py`. Takes ~1 minute. Add `--adam` for our
OG channel voice (Kokoro Adam pitched up, from settings.json): the user calls it "the OG audio" and wants it on
every video, horror included (the 9 PM video was re-voiced with it).

**New voice with a different SPEED (no redraw either):** make the new voice + timings, run `make_plan.py` + `check`,
then `python bounce/tools/retime_segs.py <clip>` (reuses every drawn scene, speeding each one up/down to its new
length; originals kept in segs/<i>/frames_old) and `story_render.py <clip> --only-post`. Scenes needing more than
x2.5 are listed: redraw only those with `--segs`. Used on the 9 PM video (Brian 54 s -> OG Adam 34 s, ~8 min).

**Storyteller voice (per story, user 2026-12-08):** for serious / horror / mystery stories the user picked
edge `en-US-BrianMultilingualNeural` ("young adult male, medium-low, warm, a YouTube storyteller").
Write `<clip>/lines.json` = [[sentence, mood], ...] with moods fast / normal / slow / whisper (fast on exciting
lines, slow + quiet on suspense), then:
`python audio_tools/storyteller.py <clip>/lines.json <clip>/audio/vo_raw.mp3 --voice en-US-BrianMultilingualNeural`
and align with `python bounce/tools/vo_prep.py <clip> <clip>/script.txt 120 0.9` (0.9 keeps the dramatic pauses;
`make_video.py voice` would squash them to 0.22 s). Example: `bounce/clips/ninepm/`. Comedy stories keep Adam.
Horror extras there: music.wav made from scratch with a dead-silent gap, a black-eyes face
(`assets/generated/faces/blackeyes.png`), and a post glitch (ffmpeg rgbashift+noise on chosen moments).

## 6. Steps

1. **Script:** pitch 3 ideas (double-meaning word + reveal + signature sound) unless the user has one. Score with
   the town-story-scripts scorecard (write at 15+). Save to `scripts/NN_<slug>.md` (next number) with the header
   fields: length, words, rule, reveal, loophole, cast, score, signature sound, how to hide it. Show the user the
   title + script and wait for a yes.
2. `python make_video.py new <slug> --text "..."`, write `make_plan.py`, run it.
3. `python make_video.py voice <slug> --target 60`
4. `python make_video.py check <slug>` until 0 problems.
5. `python make_video.py preview <slug>`, look at the contact sheets, fix, repeat once or twice.
6. **Render for upload:** 720x1280 is what we publish (much faster than 1080):
   `python bounce/tools/story_render.py bounce/clips/<slug> --res 720x1280 --samples 16 --jobs 2`
   Use `python make_video.py final <slug>` (1080x1920) only if the user asks for full quality. Run in the background.
7. **Upload pack** in the uploads folder: `../PlotBlox Videos/` (next to this project) if it exists, otherwise
   `my-videos/` inside this project (make it):
   - `NN_<Title>_720p.mp4`: out.mp4 **plus the 2 s LIKE & SUBSCRIBE end card** (user 2026-12-08):
     `python bounce/tools/end_card.py bounce/clips/<slug>/out.mp4 "../PlotBlox Videos/NN_<Title>_720p.mp4"`
     (blurred last frame, yellow LIKE &, red SUBSCRIBE, "for more stories", @PlotBlox_YT, a ding). Keep it 2 s.
   - `NN_<Title>_thumbnail.jpg`: pick candidate frames (work in the clip's `thumbwork/`), choose a face-shock or
     big-action moment that does NOT give away the reveal.
   - `NN_<Title>_upload.txt` in this shape:

```
VIDEO: NN_<Title>_720p.mp4
THUMBNAIL: NN_<Title>_thumbnail.jpg

TITLE (pick one, #1 recommended)
1. Everyone In This Town Is <X>... Except Me 😳
2. In This Town, Everybody's <X> 💀
3. I'm The Only One Who Can't <X>...

DESCRIPTION
In this town, everybody's <x>... except me. 😳 Wait till the end 💀
What did YOU think they were <x>? 👇

#shorts #inthistown #robloxstory #robloxanimation #funny #storytime #plotblox

PINNED COMMENT (post it yourself right after uploading)
Be honest... what did you think it was at first? 😭👇
```

8. Tell the user where the files are, what you checked (the pictures) and what you couldn't (the sound). Don't
   upload anything yourself unless they ask.

## 6b. Merged from roblox-in-this-town (2026-12-07, demo: `bounce/clips/two_bites/make_plan.py`)

- **Directing pass:** per line, write one idea that shows it bigger/funnier/stranger ("show it, then top it"),
  never adding story. Show the user the list with the script.
- **Plant 2-3 details early that come back** (the lunch lady crunches early, her gasp is the payoff). End on
  comment bait ("Would you take two?").
- **Few places, revisited from new angles.** Each place has its own people doing what it is for.
- **Stickers:** `"stickers": [{"text": "CRUNCH!", "on": "theo", "at": "w12", "dur": 0.5}]`, style pop | zzz |
  speed | banner ("1 WEEK LATER"). One at a time, short, never over a face.
- **Camera:** keep 3-4 s shots, but the camera never stops: `"move": "glide"` (slow drone drift) on
  `"height": "high", "fov": 50-60` group shots. Use `chest` height for close/medium, because `high` hides faces under caps.
  One close-up accent per scene for the key reaction.
- **Hook:** someone big and readable from frame 0 AND moving (run at the camera), the rule happening by ~1.5 s.
- **Faces:** shock at most twice per video; keep hands off the face (use `shock`, not `hands_on_face`).
- **`check` prints a SHOT MIX report** (2+ people in frame, close-up share, wide share, hook size) vs viral hits.
  Aim for 2+ people 40-60 %, close-ups 10-20 %. It's advice, not a blocker.
- A real 0.5-0.8 s pause after a "silent / quiet" line is the joke. Never longer than 0.8 s.

## 6c. More tools (2026-12-07, ideas from the GigaByte kit, built our own way; test clip `bounce/clips/kit_test`)

- **Actions** (plan verbs): loops `clap`, `cheer`, `dance`, `laugh` (`"until": "w9"`); one-shots `bow`, `salute`,
  `punch`, `scared`, `fist_up`, `reach`, `look_up`, `look_down` (`"keep": true` holds). Prefer a real action
  over a face change ("the whole town clapped" = everyone `clap`).
- **Faces:** new `wink smirk laugh determined confused scared` (24 -> 30). Give a character a signature look
  drawn into the face: `"face_extras": ["glasses"]` (or blush, freckles, stubble) in `avatars_classic/<name>.json`,
  then `python tools/make_faces.py --extras glasses`. Nothing covers the eyes.
- **Proof sheet first:** `python make_video.py proof <slug>` renders one still per shot in ~15 s ->
  `<clip>/proof.jpg`. Run it after `check` and before `preview`; fix the camera there.
- **Moods:** beat `"look"`: `golden`, `morning`, `overcast`, `storm`, `inferno`, `frost` (plus day, night, dusk...).
  Switching the mood on a cut is a cheap twist (sunny street -> `storm` when things go wrong).
- **Named spots:** `"place": {"leo": "center", "mia": {"spot": "front_left", "dx": 2, "yaw": 30}}`, `"to":
  "pizza_door"`. Every set has center/left/right/front/back combos (screen left = +x); cafeteria and main_street
  have their own (`counter_mid`, `behind_counter`, `pizza_door`, `ice_cream_truck`...). Plan-level `"spots"` adds more.
- **New place `main_street`:** shops with signs (PIZZA, TOYS, DONUTS, ARCADE, BAKERY, BARBER), parked ice cream
  truck, police car, van and sedans, lamps, mailbox, bench, hydrant. For "downtown / the store / the street" lines.

## 6d. Story-prompt tools (2026-12-09, "BUY Gravity" video: `bounce/clips/gravity/`)

When the user hands over a full scene-by-scene prompt, follow THE PROMPT where it differs from this file (it asked
for fast cuts: `"max_shot": 2.6`, 2-4 shots a beat; exaggerated faces, so >2 shocks is fine there).
- **Dialogue in character voices:** `<clip>/lines.json` = [[text, speaker], ...] (narrator/max = OG Adam, mom = Jenny,
  golem = deep echo) -> `python audio_tools/cast_voices.py <clip>` -> `vo_prep.py <clip> <clip>/script.txt 120`.
- **Highlighted caption words:** plan `"highlight": ["buy", "mom", ...]` -> those words show BIG and yellow.
- **Screen flashes:** beat `"flashes": [["w9", "#38bdf8", 0.8, 4]]` (time, colour, strength, fade frames).
- **See-through props** (cages, shields) never count as BLOCK: props `gravity_cage`, `gravity_shield` (auto).
- New props: gravity_cage, gravity_shield, gravity_machine, rocket_pack (hand), sky_gate, power_stone (hand).
  New set `sky_city` (floating stone platform above the clouds, glowing towers; spots gate / cage_big / hide_spot).
  New sfx: rocket, floaty, heartbeat, shield, boom, teleport, zoom, crack(_big), crunch (`bounce/tools/make_crack_sfx.py`).
- **Music from scratch per mood:** `bounce/clips/gravity/make_music.py` (playful -> emotional -> action -> silence).
- **Cliffhanger end card:** `end_card.py <in> <out> --top "PART 2?" --sub "for PART 2" --black --secs 2.5`
  (user 2026-12-09: "at the end screen add subscribe for part 2").
- Gravity timers / labels = floating signs `"over": who` (they stay where the person STARTED: hide them before the
  person flies away).

## 6e. Breathing video tools (2026-12-09, "BREATHING Costs Money": `bounce/clips/breathe/`)

- **Real body heights:** plan `"heights": {"emma": 0.74, "mom": 1.22, "g1": 1.28, "mayor": 1.32}` (Max = 1.0).
  Before this, the avatar json "height" was ignored and everyone was the same size. It scales the body in Blender
  and in the camera maths (anim.Actor.scale); floating signs over a person follow it. Scaled people shouldn't
  `sit` on chairs (they'd sink or float): stand them at the table.
- **Mask faces:** `"<expr>_m<green|red|black>"` (oxygen mask over the mouth, eyes still show), made by
  `bounce/clips/breathe/make_faces.py`; `"visor"` = a glowing red helmet visor (put it on a black-skinned head).
- **New cast:** `rv_guard` (Air Bank guard, black helmet head + "visor" face; set the face at w0 every beat),
  `rv_mayor` (black suit, red tie, neat dark hair). Script: `bounce/clips/breathe/make_cast.py`.
- **New Riverview places:** `rv_air_bank` (Mayor's HQ office, monitor wall, oxygen tanks), `rv_breath_zone`
  (OUT OF BREATH ZONE glass dome, fences, tunnel entrance; spots entrance/inside), `rv_free_forest` (giant trees,
  waterfall, glowing flowers; spots pond/tree_door), `rv_tree_control` (round room inside a tree with screens).
  Show a big place with an invisible framing box: beat `"frames": [{"name": "dome", "pos": [...], "size": [...]}]`
  + shot `"on": "prop:dome"`.
- **New props:** oxygen_scanner (hand), air_van, glass_door (see-through; slide it with a `path`).
- **New sfx:** cash, beep, breath, gasp, scan, siren, alarm, magic, amb_waterfall (`make_crack_sfx.py`).
- **More dialogue voices** in `cast_voices.py`: emma (edge Ana, a little girl), guard (Guy through a helmet radio),
  mayor (Steffan, slow + echo; Davis is refused by the server). `CAST_GAP=0.3` = calmer pauses between lines; then
  `vo_prep.py <clip> <clip>/script.txt 120 0.6` keeps the breaths (no 4th value squashes them).
- Shot "az" is measured from the way the person FACES (0 = in front of the face), not the world.
- GPU: Blender already renders on the RTX 3050 laptop GPU (checked 2026-12-09, 99 % busy during a test render).

## 7. When the user gives new feedback

Add it to this file (and to section 2's table if it's a number), so the next video gets it automatically. After a
video has been live a while, ask how it did and note views/retention in `my-notes/what-works.md`.

## 6f. Still-image stories (2026-12-09, "Never Open the Door at 12 AM")

When a prompt says "still images, no animation, only pans/zooms": stage each still as a plan beat (frozen poses,
`alive_deg` 0, plan `"stills": {"t": 1.5, "names": [...]}`), see `bounce/clips/door12/make_plan.py`. Then:
- `python bounce/tools/render_stills.py <clip> --res 360x640 --samples 6 --jobs 3` (quick look; `bounce/tools/stills_sheet.py <clip> out.jpg` tiles them), then `--res 1440x2560 --samples 16` for the real ones (~10 min for 12).
- The edit (zoom/pan, shakes, black dips, all on-screen text, captions, sfx + drone) is plain Python: copy `bounce/clips/door12/edit.py` (`--peek` = contact sheet of key moments). Voice: `bounce/clips/door12/make_voice.py` records each line alone and fits it into its time slot.
- Set names must NOT end in `_night` (the engine reads that as the night version of another set). New sets: `rv_max_house`, `rv_hallway`, `rv_safe_room`. New hand item: `tablet`. New character: `max_copy` (face `copy_smile`).

## 8. Snx mode: PlotBlox x Snx style (2026-12-10, example: `snx/scenes/scene_cracking.py`)

A second way to make the pictures: the **Snx style** skills (MIT, in `snx/snx-style*`, measured from the 20
most-viewed "In this town" Shorts) build a real-looking Blender town with textures, a real sky and the SoftGB R6 rig.
Our engine brings **everything else**: the cast, Roblox's own animations, the voice, sounds, Remotion captions and
the PlotBlox rules. Use Snx mode when the user wants the "realistic game world" look; the old engine
(`make_video.py`) stays for Riverview City sets and fast plan.json videos. **PlotBlox rules still win** (calm 3-4 s
cuts, our Adam voice, one signature sound, the format in section 1).

**Full how-to for people: `snx/GUIDE.md`** (keep it in sync when this section changes).

**One-time setup (already done on this PC):**
- Bundled in the repo (CC0, 2026-12-17): Quaternius UAL 1+2 and KayKit animations in `snx/assets/anims` (found
  automatically). Downloads: Roblox Starter Rigs + HD Faces (SoftGB, free, never re-share), ambientCG 2K
  textures, Poly Haven skies. Their folders go in `snx/snx_config.json` (gitignored: local paths).
  `python -I snx/snx-style/scripts/setup_check.py snx/snx_config.json` lists anything missing, with links.
- Scan new downloads first (zip listing: no .exe/.bat/.ps1/.py; open .blend files only with `--disable-autoexec`).

**Commands (`snx/run.py`):**
```
python snx/run.py <name> new                                  project folder snx/projects/<name>/ + scene.py to edit
python snx/run.py <name> voice "script" --pause-before Except=1.0   Adam voice, word timings, pauses before key words
python snx/run.py <name> build                                Blender builds the scene; camera check must say 0 errors
python snx/run.py <name> stills --every 60                    half-size stills -> stills/sheet.jpg: LOOK before frames
python snx/run.py <name> frames --pct 50                      every frame (60 fps) ~1.3 s/frame at 50 % on the RTX 3050
python snx/run.py <name> finish --hi cracking                 sound.json mix + Remotion captions/stickers -> out.mp4
python snx/run.py <name> look                                 measure frames vs the Snx day look numbers
```

**Scene API (inside scene.py, see the example):**
- `pb_world.sunny_day(ENV)`, `pb_world.night(ENV)`, `pb_world.suburb_street(ENV, PROPS)`, `pb_world.finish_look(sc)`,
  `pb_world.camera_check([(cam, f0, f1), ...])`, `pb_world.scene_info(OUT, END)` (always last).
- `pb_bridge.spawn(name, "pb_kai", CHARS, height=1.3, faces=(("I Am Not Amused.png", 1), ("Shocked.png", F(3.5))))`:
  ANY of our characters (`assets/avatars_classic`, `pb_bridge.cast()`), real Roblox clothes + hair, on the Snx rig.
  Faces: HD face file names, or ours (`assets/generated/faces`). Kids 1.25-1.35 m, adults 1.7-1.85 m.
- `pb_bridge.play(a, "laugh", f0, f1, speed, offset)`: Roblox's own clips (laugh, biglaugh, clap, cheer, dance,
  wave, point, confused, whoa, idle, sit, walk, run...). Random `offset` per person so a crowd isn't in sync.
- `pb_bridge.add(a, f0, f1, {"head.turn": 28}, ease=8, osc=...)`: acting on top (our channel names, degrees).
- `pb_bridge.walk(a, [(x, y, z), ...], f0, speed_mps=1.3)`: path + matched Roblox walk. Call `pb_bridge.bake()` once
  after all play/add/walk calls.
- `mode="snx"` in spawn makes the character ride the Snx bones instead, for `mod_mocap` clips (UAL/KayKit/CMU:
  idle_phone, sit_talk, sneak, run_scared, fall, getup...). Don't mix the two modes on one character.
- `rz` 0 faces +y; the camera usually sits at -y looking +y, so people facing it use rz 180.

**Camera (Snx grammar at PlotBlox pace):** the camera never stops (2-key LINEAR push of ~+16-40 % over the shot,
`mod_cam.drift_shot`), a slow dutch roll of 2-5 deg on about 1 shot in 3, and a **crash push** (to ~1.2 m in
0.4 s) only on the story's key word, with the face change on the same beat. Shots stay 3-4 s (our rule, not their
1.4 s). Normal lens 54-60 deg, faces 49-54 deg, no depth-of-field blur. Aim close-ups at head height (target z =
standing height - 0.1). Every shot passes `camera_check` before stills; a FAIL stops the render.

**Light (lessons from the first test, 2026-12-10):** the sun must shine FROM BEHIND THE CAMERA onto the faces
(`sun_dir` y has the same sign as the camera's look direction). Backlit = every face in shade, and that was the
"bad lighting". Daytime windows are glass, not lamps. Summer paint x1.6 saturation, AgX Punchy, white balance 7400,
exposure +0.4. Targets (Snx day_warm): luma 0.42, contrast 0.22, saturation 0.54, warm highlights; check with `look`.

**Checks (all must pass):** Snx camera check (0 errors), the stills sheet looked at, faces read on the key words,
nobody inside a wall/fence/car (Snx `snx-style-3d-bugs-check` for props-heavy scenes), and our own rules: no
back-of-head shots, people big enough, the picture shows what the line says.

**Sound + finish:** `sound.json` = `{"bed": ["amb_suburb.wav", -16], "cues": [[t, "whoosh_1.wav", -9], ...]}` from
`assets/sfx` (186 sounds; a whoosh on each crash push). `stickers.json` / `flashes.json` use the Remotion formats
(section 4b). `finish` draws the bouncy Fredoka captions (`--hi` words big and yellow), stickers and flashes on the
Snx frames (`frame_fmt` prop). Without Remotion it falls back to the Snx one-word caption burner.

**Known fixes:** the SoftGB rig switches its head type with drivers; `pb_bridge` removes them, otherwise its default
grin head shows through ours. The rig's own Upperarm/Upperleg are the only limb bones we follow (R6 limbs are rigid).
Placeholder houses, trees and cars are Snx stand-ins until the Sketchfab models (American House, oak set, conifer
pack, passenger car pack, US mailbox: CC BY, credit them in the description) go into `snx_config.json` "props".
