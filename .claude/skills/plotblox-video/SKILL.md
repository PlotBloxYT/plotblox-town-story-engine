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

### Question your own animation, then look (every video, before preview)

Run `python make_video.py animcheck <slug>`. It answers these questions from the plan (ok / NO), then renders a
still in Blender at the peak of every action -> `<clip>/animproof.jpg` (~20 s):
idle calm? shock at most twice? every loop has an until? 0.4 s between one person's actions? nobody gestures
while walking? at most 3 people looping? every line has a real action?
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

Our narrator is Kokoro `am_adam`, fast and pitched up. It is already in `settings.json`:
provider kokoro, speed 1.25 (user 2026-12-08: "slow it down a bit"; was 1.35), pitch 1.3, pitch_mode "smooth",
pitch_after 1.15, tone "clean". At 1.25 a 60 s video is ~275-285 words.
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

## 7. When the user gives new feedback

Add it to this file (and to section 2's table if it's a number), so the next video gets it automatically. After a
video has been live a while, ask how it did and note views/retention in `my-notes/what-works.md`.
