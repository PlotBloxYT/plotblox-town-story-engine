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
"alive_deg": 0.5,      steady: tiny idle sway only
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

## 5. Voice (fixed: don't change it)

Our narrator is Kokoro `am_adam`, fast and pitched up. It is already in `settings.json`:
provider kokoro, speed 1.35, pitch 1.3, pitch_mode "smooth", pitch_after 1.15, tone "clean".
Don't switch to edge/Andrew or the old "trend" tone unless the user asks. Reference sample:
`examples/cracking/voice_plotblox.mp3` (the raw voice before the tweaks: `voice_raw.mp3`).
If `settings.json` is missing these values (an older setup), put them in. The free offline Kokoro voice downloads
once with `python setup_check.py --kokoro`.
Claude can't hear: always ask the user to listen before uploading.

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
   `python bounce/tools/story_render.py bounce/clips/<slug> --res 720x1280 --samples 16 --jobs 3`
   Use `python make_video.py final <slug>` (1080x1920) only if the user asks for full quality. Run in the background.
7. **Upload pack** in the uploads folder: `../PlotBlox Videos/` (next to this project) if it exists, otherwise
   `my-videos/` inside this project (make it):
   - `NN_<Title>_720p.mp4` (copy of out.mp4)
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

## 7. When the user gives new feedback

Add it to this file (and to section 2's table if it's a number), so the next video gets it automatically. After a
video has been live a while, ask how it did and note views/retention in `my-notes/what-works.md`.
