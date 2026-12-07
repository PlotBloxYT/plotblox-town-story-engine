"""Swap every spoken "Huss. Huss. Huss." in a clip's narration for a real sound clip (the trend's huss sound).

    python bounce/tools/huss_swap.py <clip_dir> [sound=assets/sfx_user/huss.mp3] [gain_db=0]

Run after `make_video.py voice`. Reads audio/vo.wav + timings.json (first run backs them up as vo_tts.wav and
timings_tts.json, and always starts from those, so it can be re-run safely). Each run of three "huss" words is
cut out and the sound is put in its place. If the sound is longer than the gap, the rest of the voice is pushed
later and every later word time moves with it, so captions and staging ("wN") stay in sync.
"""
import json
import os
import shutil
import subprocess
import sys
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SR = 48000


def read(path):
    tmp = path + ".tmp48.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ar", str(SR), "-ac", "1", tmp], check=True)
    f = wave.open(tmp)
    a = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768
    f.close()
    os.remove(tmp)
    return a


def write(path, a):
    w = wave.open(path, "wb")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()


def rms(a):
    a = a[np.abs(a) > 0.01]
    return float(np.sqrt(np.mean(a ** 2))) if len(a) else 0.1


def is_huss(w):
    return w.lower().strip(".,!?\"'") == "huss"


def main():
    clip = sys.argv[1]
    sound = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "assets", "sfx_user", "huss.mp3")
    gain_db = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    A = os.path.join(clip, "audio")
    vo, tj = os.path.join(A, "vo.wav"), os.path.join(clip, "timings.json")
    vo0, tj0 = os.path.join(A, "vo_tts.wav"), os.path.join(clip, "timings_tts.json")
    if not os.path.exists(vo0) or os.path.getmtime(vo) > os.path.getmtime(vo0) + 1:   # new voice made since
        shutil.copy(vo, vo0)
        shutil.copy(tj, tj0)
    voice = read(vo0)
    T = json.load(open(tj0, encoding="utf8"))
    words, times = T["words"], [list(t) for t in T["times"]]
    snd = read(sound)
    snd *= (rms(voice) / rms(snd)) * 10 ** (gain_db / 20)
    fade = int(0.01 * SR)
    snd[:fade] *= np.linspace(0, 1, fade)
    snd[-fade:] *= np.linspace(1, 0, fade)
    L = len(snd) / SR

    # runs of consecutive huss words
    runs, i = [], 0
    while i < len(words):
        if is_huss(words[i]):
            j = i
            while j + 1 < len(words) and is_huss(words[j + 1]):
                j += 1
            runs.append((i, j))
            i = j + 1
        else:
            i += 1

    out, cur, shift = [], 0, 0.0      # cur: position in the original voice (samples); shift: seconds added so far
    new_times = [list(t) for t in times]
    for (i, j) in runs:
        s = times[i][0]
        e = times[j + 1][0] - 0.05 if j + 1 < len(words) else times[j][1]
        gap = max(0.0, e - s)
        out.append(voice[cur:int(s * SR)])
        out.append(snd)
        extra = max(0.0, L - gap)
        if gap > L:
            out.append(np.zeros(int((gap - L) * SR), np.float32))
        cur = int(e * SR)
        n = j - i + 1                       # captions: spread the huss words over the sound
        for k in range(n):
            new_times[i + k] = [round(s + shift + L * k / n, 3), round(s + shift + L * (k + 1) / n, 3)]
        for k in range(j + 1, len(words)):
            new_times[k] = [round(t + extra, 3) for t in new_times[k]]
        shift += extra
    out.append(voice[cur:])
    a = np.concatenate(out)
    write(vo, a)
    T["times"] = new_times
    T["duration"] = round(len(a) / SR, 3)
    json.dump(T, open(tj, "w", encoding="utf8"), indent=0)
    print("huss swapped: %d spots, sound %.2fs, voice %.1fs -> %.1fs" % (len(runs), L, len(voice) / SR, len(a) / SR))


if __name__ == "__main__":
    main()
