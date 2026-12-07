"""Builds plan.json for "Everybody's Cracking" (v2: calmer). Run: python make_plan.py <clip_dir>

v2 notes (user feedback 2026-12-07): slower cuts (one shot per 3-4 s), steady characters (small idle sway, held
poses, no hops or arm-waving crowd loops), real actions (Mr. Fogg throws his mailbag), a busier town (more
extras, set dressing, a bus), and our own signature sound "Crack. Crack. Crack." instead of huss.
"""
import json
import os
import re
import sys

clip = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
CAST = {"leo": "red", "dad": "dad", "mom": "mom", "grandma": "grandma", "mayor": "mayor", "jax": "jax",
        "mia": "mia", "teacher": "teacher", "fogg": "fogg"}


def W(text, word, n=1, off=0.0):
    """'wN' for the n-th occurrence of `word` in the beat text (so word indices are never miscounted)."""
    toks = [re.sub(r"[^a-z0-9'-]", "", x.lower()) for x in text.split()]
    hits = [i for i, x in enumerate(toks) if x == word.lower()]
    i = hits[n - 1]
    return "w%d" % i + ("%+.2f" % off if off else "")


def crack(who, at, side="r", f="furious", snd="crack", gain=0.9):
    """A 'crack': a held strain pose + our crack sound. Held (keep) so nobody flaps back and forth."""
    pose = {"r": "flex_r", "l": "flex_l", "up": "both_arms_up"}[side]
    return [{"who": who, "do": "pose", "pose": pose, "face": f, "at": at, "keep": True},
            {"who": who, "do": "sfx", "name": snd, "gain": gain, "at": at}]


def face(who, f, at):
    return {"who": who, "do": "face", "face": f, "at": at}


def pose(who, p, at, f=None):
    d = {"who": who, "do": "pose", "pose": p, "at": at, "keep": True}
    if f:
        d["face"] = f
    return d


def rest(who, at, f=None):
    d = {"who": who, "do": "pose", "pose": "neutral", "at": at, "keep": True}
    if f:
        d["face"] = f
    return d


def shot(on, at, size="medium", height="chest", az=0, **kw):
    d = {"on": on, "at": at, "size": size, "height": height, "az": az, "move": "push", "amount": 0.12}
    d.update(kw)
    return d


# set dressing: the town is never empty
PARK = [{"prop": "bleachers", "pos": [-15, -13, 0], "yaw": 10}, {"prop": "swing_set", "pos": [16, -12, 0], "yaw": -20},
        {"prop": "bike", "pos": [-7, -8, 0], "yaw": 70}, {"prop": "skateboard", "pos": [7, -7, 0.05], "yaw": 30}]
DRIVE = [{"prop": "bike", "pos": [5.5, -6, 0], "yaw": -60}, {"prop": "skateboard", "pos": [-5, -4, 0.05], "yaw": 20}]
TABLE = [{"prop": "plate_stack", "on": "dining_table", "x": -6}, {"prop": "cookie_jar", "on": "dining_table", "x": 6}]
ROOM = [{"prop": "console", "pos": [4.5, -6.5, 0], "yaw": 0}, {"prop": "lamp", "pos": [-4.5, -6.5, 0]}]

B = []

# 0 HOOK: a whole crowd charges in behind Dad; everyone strains at once on "cracking".
t = "In this town, everybody's cracking. Except me."
B.append(dict(text=t, set="park", place={"dad": [0, -4, 0], "leo": [-11, 4.5, 30]},
    do=[{"who": "dad", "do": "run", "to": [0, 2.5], "at": 0}, *crack("dad", W(t, "cracking"), "up"),
        face("leo", "sad", W(t, "except")), pose("leo", "shrug", W(t, "except"))],
    followers=[{"leader": "dad", "n": 12, "cols": 4, "gap": 4.2, "back": 3.2, "row": 3.8, "gait": "run"}],
    sfx=[["whoosh", 0, 0.6]], props=PARK,
    shots=[shot("dad", 0, "medium", "ground", 25, follow=True, kick=W(t, "cracking")),
           shot("leo", W(t, "except"), "close", "chest", 10)],
    life=[3, 2]))

# 1 Dad + Mom at home, one shot on both
t = "Dad cracks every morning. Mom cracks before dinner."
B.append(dict(text=t, set="driveway", place={"dad": [-2.5, 1, 20], "mom": [2.5, 1, -20]},
    do=[*crack("dad", W(t, "cracks"), "r", "pain"), *crack("mom", W(t, "cracks", 2), "l", "furious")],
    props=DRIVE, shots=[shot(["dad", "mom"], 0, "medium", "chest", 0)], life=[2, 0]))

# 2 Grandma at the park in front of everyone (busy park)
t = "Even Grandma cracks at the park, in front of everyone."
B.append(dict(text=t, set="park", place={"grandma": [0, 1.5, 0]},
    do=[*crack("grandma", W(t, "cracks"), "up", "evil")], props=PARK,
    shots=[shot("grandma", 0, "wide", "chest", 25, punch=W(t, "cracks"))], life=[2, 3]))

# 3 heard across town: Crack. Crack. Crack. (school street, bus passes)
t = "You can hear it from across town. Crack. Crack. Crack."
B.append(dict(text=t, set="school_front", place={"leo": [0, 1, 0], "jax": [-4, 0.5, 35], "mia": [4, 0.5, 0]},
    do=[face("leo", "worried", W(t, "hear")), {"who": "jax", "do": "look", "turn": 50, "at": W(t, "crack")},
        face("jax", "shock", W(t, "crack")),
        face("mia", "shock", W(t, "crack", 2)), {"who": "leo", "do": "shock", "at": W(t, "crack", 3)}],
    sfx=[["crack", W(t, "crack"), 1.0], ["crack", W(t, "crack", 2), 1.0], ["crack", W(t, "crack", 3), 1.1]],
    shots=[shot(["jax", "leo", "mia"], 0, "medium", "chest", 0, punch=W(t, "crack", 3))],
    life=[5, 2], bus=W(t, "hear")))

# 4 louder = famous; Dad cracks so loud the windows shake (camera shake)
t = "The louder you crack, the more famous you get. Dad cracked so loud once, the windows shook."
B.append(dict(text=t, set="driveway", place={"dad": [0, 2, 0], "mom": [-4.5, 0, 35]},
    do=[pose("dad", "hips", W(t, "famous"), "smug"), *crack("dad", W(t, "cracked"), "up", "furious", "crack_big", 1.0),
        {"who": "mom", "do": "shock", "at": W(t, "windows")}],
    sfx=[["plate", W(t, "shook"), 0.6]], props=DRIVE,
    shots=[shot("dad", 0, "medium", "ground", 15),
           shot(["dad", "mom"], W(t, "cracked"), "wide", "chest", 10, shake=[W(t, "cracked"), W(t, "shook", 1, 0.6)])],
    life=[2, 0]))

# 5 the mayor on live TV (press mic, a crowd behind him)
t = "The mayor cracked on live TV. Everybody clapped."
B.append(dict(text=t, set="park", place={"mayor": [0, 1, 0]},
    props=PARK + [{"prop": "microphone", "name": "mic", "pos": [1.6, 2.4, 0]}],
    do=[*crack("mayor", W(t, "cracked"), "l", "smug"), face("mayor", "grin", W(t, "clapped"))],
    followers=[{"leader": "mayor", "n": 10, "cols": 5, "gap": 4.2, "back": 4, "row": 3.8}],
    not_shown={"tv": "he cracks at a press mic in front of the news cameras, not on a TV set"},
    shots=[shot("mayor", 0, "medium", "chest", 15, punch=W(t, "cracked"))], life=[0, 0]))

# 6 the mailman: Mr. Fogg cracks, then THROWS his mailbag across the street
t = "Even the mailman cracks on his route. Mr. Fogg cracked so hard last week, his mailbag flew across the street."
tw = W(t, "mailbag")
B.append(dict(text=t, set="school_front", place={"fogg": [-2, 1.5, 15]},
    do=[{"who": "fogg", "do": "hold", "item": "mailbag", "at": 0, "until": W(t, "cracked"), "arm": "down"},
        *crack("fogg", W(t, "cracked"), "up", "pain"),
        {"who": "fogg", "do": "throw", "at": tw, "face": "furious"},
        face("fogg", "shock", W(t, "across"))],
    props=[{"prop": "mailbag", "name": "mailbag", "pos": [-1.2, 1.2, 4.6], "show": W(t, "cracked"),
            "path": [[W(t, "cracked"), -2.2, 1.2, 0, 4.6, 0], [tw, -1.0, 1.6, 0, 6.0, 0],
                     [W(t, "across"), 8, 0.5, 200, 7.0, 180], [W(t, "street", 1, 0.3), 17, -1.5, 400, 0.2, 360]]}],
    sfx=[["hit_soft", W(t, "street", 1, 0.3), 0.6]],
    not_shown={"flew": "the mailbag flies across the street after Fogg throws it (moving prop)"},
    shots=[shot("fogg", 0, "medium", "chest", 30), shot("prop:mailbag", W(t, "flew"), "wide", "chest", 0)],
    life=[4, 2], bus=W(t, "route")))

# 7 me: alone in my room, trying hard. Nothing.
t = "Me? I've tried so hard. I squeeze my eyes shut. I hold my breath. I push with everything I've got. Nothing. Not even a tiny one."
B.append(dict(text=t, set="bedroom", place={"leo": [0, 0, 0]}, props=ROOM,
    do=[face("leo", "worried", 0), pose("leo", "flex_r", W(t, "squeeze"), "sleep"),
        pose("leo", "both_arms_up", W(t, "push"), "pain"), pose("leo", "shrug", W(t, "nothing"), "sad"),
        face("leo", "teary", W(t, "tiny"))],
    sfx=[["ui_error", W(t, "nothing"), 0.5]],
    shots=[shot("leo", 0, "medium", "chest", 15, amount=0.3), shot("leo", W(t, "push"), "close", "chest", -15)],
    life=[0, 0]))

# 8 family at dinner
t = "Dad says it skips a generation. Grandma says it skipped me."
B.append(dict(text=t, set="dining_room", place={"dad": [-8, -10, 0], "grandma": [8, -10, 0], "leo": [0, -10, 0]},
    props=TABLE,
    do=[{"who": "dad", "do": "sit", "on": "chair1", "at": 0}, {"who": "grandma", "do": "sit", "on": "chair5", "at": 0},
        {"who": "leo", "do": "sit", "on": "chair3", "at": 0}, face("dad", "neutral", 0),
        {"who": "grandma", "do": "point", "xy": [0, -10], "at": W(t, "grandma")}, face("grandma", "smug", W(t, "grandma")),
        face("leo", "sad", W(t, "skipped"))],
    shots=[shot(["dad", "leo", "grandma"], 0, "medium", "chest", 0)], life=[0, 0]))

# 9 school: Jax tells everyone, the class laughs (busy hallway)
t = "At school, Jax tells everyone I've never cracked once. The whole class laughs."
B.append(dict(text=t, set="school_hall", place={"jax": [-2.5, 0, 20], "leo": [2.5, 0, -20]},
    do=[{"who": "jax", "do": "point", "xy": [2.5, 0], "at": W(t, "tells")}, face("jax", "grin", W(t, "tells")),
        face("leo", "blushing", W(t, "never")), face("jax", "joy", W(t, "laughs"))],
    shots=[shot(["jax", "leo"], 0, "medium", "chest", 0)], life=[3, 2]))

# 10 the teacher laughs; Mia: not built for it
t = "Even my teacher laughs. My best friend Mia says, maybe you're just not built for it."
B.append(dict(text=t, set="school_hall", place={"teacher": [-3, 0, 30], "mia": [2.5, 0, -30], "leo": [7, -2.5, -50]},
    do=[face("teacher", "joy", W(t, "laughs")), pose("teacher", "hips", W(t, "laughs")),
        pose("mia", "shrug", W(t, "maybe"), "worried"), face("leo", "sad", W(t, "built"))],
    shots=[shot("teacher", 0, "medium", "chest", 20), shot("mia", W(t, "mia"), "medium", "chest", -20)],
    life=[2, 3]))

# 11 night training: Crack. Crack. Crack. (our signature sound)
t = "So every night, I trained. In the park. In the dark. Crack. Crack. Crack."
B.append(dict(text=t, set="playground", place={"leo": [-8, 1, -90]},
    do=[{"who": "leo", "do": "run", "to": [0, 1.5], "at": 0}, {"who": "leo", "do": "turn", "yaw": 0, "at": W(t, "in")},
        *crack("leo", W(t, "crack"), "r", "furious"), *crack("leo", W(t, "crack", 2), "l", "furious"),
        *crack("leo", W(t, "crack", 3), "up", "furious", "crack", 1.1)],
    shots=[shot("leo", 0, "wide", "chest", 30, follow=True), shot("leo", W(t, "crack"), "medium", "ground", 0)],
    life=[0, 0]))

# 12 the weeks
t = "Week one. Nothing. Week two. A little sound. Week three."
B.append(dict(text=t, set="playground", place={"leo": [0, 1, 0]},
    signs=[{"text": "WEEK 1", "over": "leo", "show": 0, "hide": W(t, "week", 2)},
           {"text": "WEEK 2", "over": "leo", "show": W(t, "week", 2), "hide": W(t, "week", 3)},
           {"text": "WEEK 3", "over": "leo", "show": W(t, "week", 3)}],
    do=[pose("leo", "flex_r", 0, "pain"), pose("leo", "shrug", W(t, "nothing"), "sad"),
        *crack("leo", W(t, "little"), "l", "furious", "crack", 0.4), *crack("leo", W(t, "three"), "up", "furious")],
    shots=[shot("leo", 0, "medium", "chest", 15, amount=0.3)], life=[0, 0]))

# 13 Mia heard it from her house
t = "Mia heard it from her house."
B.append(dict(text=t, set="bedroom", place={"mia": [0, 0, 0]}, props=ROOM,
    do=[{"who": "mia", "do": "shock", "at": W(t, "heard")}], sfx=[["crack", 0, 0.5]],
    shots=[shot("mia", 0, "close", "chest", 15)], life=[0, 0]))

# 14 week four: Mr. Fogg drops his mailbag
t = "Week four. Mr. Fogg dropped his mailbag."
B.append(dict(text=t, set="school_front", place={"fogg": [0, 1.5, 0]},
    signs=[{"text": "WEEK 4", "pos": [0, -2.5, 7.2], "show": 0}],
    do=[{"who": "fogg", "do": "hold", "item": "mailbag", "at": 0, "until": W(t, "dropped"), "arm": "down"},
        {"who": "fogg", "do": "shock", "at": W(t, "dropped")}],
    props=[{"prop": "mailbag", "name": "mailbag", "pos": [0.9, 1.6, 2.2], "show": W(t, "dropped"),
            "path": [[W(t, "dropped"), 0.9, 1.6, 0, 2.2, 0], [W(t, "mailbag"), 0.9, 1.9, 30, 0.2, 80]]}],
    sfx=[["crack", 0, 0.6], ["hit_soft", W(t, "mailbag"), 0.7]],
    shots=[shot("fogg", 0, "medium", "chest", 20)], life=[4, 1]))

# 15 the Great Crack-Off is announced
t = "Then the mayor made it official. The Great Crack-Off. Whoever cracks the biggest one wins the whole town."
B.append(dict(text=t, set="park", place={"mayor": [0, 1, 0]},
    props=PARK + [{"prop": "microphone", "name": "mic", "pos": [1.5, 2.4, 0]}],
    signs=[{"text": "GREAT CRACK-OFF", "pos": [0, -2, 7.6], "show": W(t, "great"), "size": 1.2}],
    do=[pose("mayor", "point", W(t, "official"), "smug"), pose("mayor", "both_arms_up", W(t, "great"), "joy"),
        pose("mayor", "hips", W(t, "whoever"), "evil")],
    sfx=[["ui_maximize", W(t, "great"), 0.7]],
    followers=[{"leader": "mayor", "n": 12, "cols": 6, "gap": 4.2, "back": 5, "row": 3.8}],
    shots=[shot("mayor", 0, "medium", "chest", 15), shot("mayor", W(t, "great"), "wide", "chest", 0)], life=[0, 0]))

# 16 lined up; Jax: a tiny crack; Dad cracks one; the crowd goes wild
t = "Everybody lined up in the park. Jax went first. A tiny crack. Dad cracked one. The crowd went wild."
B.append(dict(text=t, set="park", place={"jax": [-2.5, 1.5, 15], "dad": [2.5, 1.5, -15]},
    do=[*crack("jax", W(t, "tiny"), "r", "pain", "crack", 0.35), pose("jax", "shrug", W(t, "dad"), "blushing"),
        *crack("dad", W(t, "cracked"), "up", "furious", "crack", 1.0)],
    followers=[{"leader": "jax", "n": 10, "cols": 5, "gap": 4.2, "back": 5.5, "row": 3.8}],
    props=PARK,
    shots=[shot("jax", 0, "medium", "chest", 20), shot("dad", W(t, "dad"), "medium", "ground", -15)], life=[2, 2]))

# 17 Grandma cracks two at once; people cried; the mayor cracks three
t = "Grandma cracked two at once. People cried. Then the mayor stepped up. He cracked three. Everyone bowed. Nobody could beat that."
B.append(dict(text=t, set="park", place={"grandma": [-3, 1.5, 15], "mom": [-7, 0.5, 35], "mayor": [3.5, 1.5, -15]},
    do=[*crack("grandma", W(t, "cracked"), "l", "evil"), *crack("grandma", W(t, "two"), "r", "evil"),
        face("mom", "sob", W(t, "cried")),
        pose("mayor", "hips", W(t, "stepped"), "smug"),
        *crack("mayor", W(t, "three"), "up", "evil", "crack_big", 0.9),
        pose("grandma", "hands_on_face", W(t, "bowed"), "shock")],
    followers=[{"leader": "grandma", "n": 10, "cols": 5, "gap": 4.2, "back": 6, "row": 3.8}],
    not_shown={"bowed": "the crowd bows its heads in awe (shown by their shock)"},
    props=PARK,
    shots=[shot("grandma", 0, "medium", "chest", 15), shot("mayor", W(t, "stepped"), "medium", "chest", -15)],
    life=[0, 0]))

# 18 my turn; Jax yells; Mia worried
t = "Then it was my turn. The whole town went quiet. Jax yelled, he can't do it. Even Mia looked worried."
B.append(dict(text=t, set="park", place={"leo": [0, -3, 0], "jax": [-6, 1, 15], "mia": [6, 1, -15]},
    do=[{"who": "leo", "do": "walk", "to": [0, 1.5], "at": 0}, face("leo", "worried", W(t, "quiet")),
        {"who": "jax", "do": "point", "xy": [0, 1.5], "at": W(t, "yelled")}, face("jax", "evil", W(t, "yelled")),
        pose("mia", "hands_on_face", W(t, "mia"), "worried")],
    followers=[{"leader": "leo", "n": 10, "cols": 5, "gap": 4.2, "back": 6, "row": 3.8}],
    props=PARK,
    shots=[shot("leo", 0, "medium", "chest", 0, follow=True), shot(["jax", "leo", "mia"], W(t, "jax"), "wide", "chest", 0)],
    life=[0, 0]))

# 19 eyes closed... Crack. Crack. Crack. (power building)
t = "I closed my eyes. I thought about every night in the dark. Crack. Crack. Crack."
B.append(dict(text=t, set="park", place={"leo": [0, 1.5, 0]}, props=PARK,
    do=[face("leo", "sleep", W(t, "closed")), pose("leo", "think", W(t, "thought"), "sleep"),
        *crack("leo", W(t, "crack"), "r", "furious"), *crack("leo", W(t, "crack", 2), "l", "furious"),
        *crack("leo", W(t, "crack", 3), "up", "furious", "crack", 1.1)],
    shots=[shot("leo", 0, "close", "chest", 0, amount=0.35), shot("leo", W(t, "crack"), "medium", "ground", 10)],
    life=[0, 0]))

# 20 everything I had. CRACK. The ground shook.
t = "I gave it everything I had. Crack. The ground shook."
B.append(dict(text=t, set="park", place={"leo": [0, 1.5, 0], "dad": [-5, -1, 20], "jax": [5, -1, -20]}, props=PARK,
    do=[*crack("leo", W(t, "crack"), "up", "furious", "crack_big", 1.3),
        {"who": "dad", "do": "fall_back", "at": W(t, "ground")}, {"who": "jax", "do": "fall", "at": W(t, "shook")}],
    not_shown={"gave": "gave it his all (effort); nothing is handed over"},
    shots=[shot(["dad", "leo", "jax"], 0, "medium", "ground", 0, kick=W(t, "crack"),
                shake=[W(t, "crack"), W(t, "shook", 1, 0.5)])],
    life=[0, 0]))

# 21 REVEAL: the statue split in half
t = "The whole statue split right in half. Silence. Then everybody screamed."
B.append(dict(text=t, set="park", place={"leo": [-3.5, 2.5, 25]},
    props=PARK + [{"prop": "statue_broken", "name": "statue", "pos": [2.5, -2.5, 0], "scale": 1.3},
                  {"prop": "fallen_slab", "name": "rock", "pos": [9, -4, 0], "scale": 0.5, "yaw": 30}],
    do=[pose("leo", "both_arms_up", 0, "shock"), face("leo", "scream", W(t, "screamed"))],
    followers=[{"leader": "leo", "n": 12, "cols": 6, "gap": 4.2, "back": 9, "row": 3.8}],
    sfx=[["crack_big", 0, 0.8]],
    shots=[shot("prop:statue", 0, "medium", "ground", 0), shot("leo", W(t, "silence"), "medium", "chest", -35)],
    life=[0, 0]))

# 22 punchline
t = "Yeah. In this town, we crack rocks. With our bare hands. What did you think?"
B.append(dict(text=t, set="park", place={"leo": [-1.5, 2.5, 0]},
    props=PARK + [{"prop": "statue_broken", "name": "statue", "pos": [4, -3, 0], "scale": 1.3},
                  {"prop": "fallen_slab", "name": "rocks", "pos": [-8, -5, 0], "scale": 0.5, "yaw": -20}],
    do=[pose("leo", "hips", 0, "smug"), pose("leo", "flex_r", W(t, "bare"), "grin"),
        {"who": "leo", "do": "point", "xy": [-1.5, 14], "at": W(t, "what")}, face("leo", "sus", W(t, "what"))],
    not_shown={"hands": "bare hands = he flexes his arms; nothing is handed over"},
    shots=[shot("leo", 0, "medium", "chest", -30), shot("leo", W(t, "what"), "close", "chest", 0)],
    life=[2, 2]))

plan = {"cast": CAST, "alive_deg": 0.5, "max_shot": 4.0, "beats": B}
json.dump(plan, open(os.path.join(clip, "plan.json"), "w", encoding="utf8"), indent=1)
print(len(B), "beats")
