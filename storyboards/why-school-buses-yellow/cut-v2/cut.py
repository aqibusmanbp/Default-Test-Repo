#!/usr/bin/env python3
"""Video 3: stock vectors in motion, the ElevenLabs voice, captions on the spoken words.

    python3 prep.py <vectors dir>                      once, cuts the Freepik vectors into art/
    python3 cut.py <work dir> <out.mp4> [--scale 0.5] [--song tutorial|pop] [--audio-only]

Everything is laid out at 1080 x 1920; --scale 0.5 gives the 540 x 960 draft.
"""
import json
import math
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30

# voice pieces: source in, source out, index of the first word (cuts fall inside the recorded pauses)
VOICE = [(0.0, 1.30, 0), (1.36, 4.95, 3), (5.10, 12.75, 11), (12.90, 17.55, 29), (17.70, 23.20, 45), (23.27, 24.15, 60),
         (24.25, 28.25, 62), (28.40, 35.05, 70), (35.20, 39.10, 82), (39.20, 40.60, 93), (40.70, 42.90, 97)]
# the picture is cut on the beat of a 125 BPM track that starts on frame 0; its last hit lands on "up to you"
BEAT, FIRST, HIT, END = 0.48, 1.55 + 0.96, 90 * 0.48, 95 * 0.48
HOOK = ("vo_hook.mp3", 0.0, 1.82, 0.20, 1.9)            # the question, spoken while it is on screen: source in and out, when, gain in dB to match vo.mp3
EARLY, LATE = -0.30, 0.18            # how far a cut may sit from its word to reach a beat

# licensed tracks, kept out of git. parts: (track second, video second); tempo brings a track to 125 BPM
SONGS = {
    "tutorial": {"file": "music-tutorial.wav", "tempo": 1, "parts": [(16 * 1.92, 0)], "fade": 0.03},   # Upbeat Tutorial, MrOrangeAudio: bars 17 to 40 in one piece, all at full strength
    "pop": {"file": "music-pop.wav", "tempo": 125 / 122, "parts": [(0.963, 0)], "fade": 2.2},             # Energetic Pop, BackgroundAudios
}
UNDER = -14                          # the bed against the voice, in LU: one level from the first frame to the last, it never drops or dims

# caption pages: words on the page, words marked yellow, words on the first line
PAGES = [(3, None, 3), (8, (5, 6), 5), (4, (2, 4), 2), (4, None, 4), (2, None, 2), (2, None, 2), (3, (1, 3), 3), (3, (1, 3), 3),
         (6, (3, 6), 3), (4, None, 4), (6, (3, 6), 3), (7, (5, 7), 4), (5, (3, 5), 3), (3, (1, 3), 3),
         (2, (1, 2), 2), (5, None, 2), (3, (1, 3), 1), (6, (3, 6), 3), (4, None, 2), (2, (1, 2), 2),
         (4, (1, 4), 2), (7, (6, 7), 4), (4, None, 4), (6, None, 6)]

# shots: the word that starts it, layout, scene in scenes.js
#   panel: picture on top, words below.  full: picture fills the frame, words on a card.  type: words only.  end: end card
SHOTS = [(None, "panel", "hook"), (3, "panel", "y1939"), (11, "panel", "nostandard"), (15, "type", "type"),
         (23, "panel", "tools"), (29, "panel", "fan"), (35, "panel", "roller"), (45, "panel", "spot"),
         (54, "panel", "morning"), (57, "panel", "evening"), (60, "full", "can"), (67, "full", "can2"),
         (70, "panel", "y1978"), (76, "panel", "spray"), (82, "panel", "row"), (86, "panel", "school"), (93, "end", "end")]

# one colour path for every clip, so the brand yellow is the same in each shot
TO709 = "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709"
TAGS = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]


def run(*a):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)


def on_beat(x):
    """the beat between EARLY and LATE of x"""
    return math.floor((x + LATE) / BEAT) * BEAT


def timeline():
    words = json.load(open(os.path.join(HERE, "audio", "vo_words.json")))
    cuts = {sh[0] for sh in SHOTS if sh[0] is not None}
    t, place, gaps = 0.0, [], []
    for a, b, w in VOICE:
        g = 0.0
        if w == 0:
            g = FIRST
        elif w in cuts:
            x = t + words[w][1] - a - 0.10
            g = on_beat(x) - x
        elif w == 62:
            g = 0.20                                    # a held breath after "The catch?"
        elif w == 97:
            g = HIT - (t + words[100][1] - a)
        gaps.append(round(g, 2))
        t += g
        place.append((a, b, t))
        t += b - a
    print("pauses changed by", gaps, "s")
    assert all(EARLY - 0.01 <= g <= LATE + 0.15 for g in gaps[1:]), gaps

    def out(x):
        for a, b, s in place:
            if a - 0.06 <= x <= b:
                return s + x - a
        raise SystemExit(f"word at {x} falls in a cut")
    return [[w, round(out(a), 3), round(out(b), 3)] for w, a, b in words], place, round(END * FPS) / FPS


def loudness(path):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(e[e.rindex("I:") + 2:].split()[0])


def pcm(path, af="anull"):
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-af", af, "-ar", "48000", "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, "f4").reshape(-1, 2).astype(float)


def save(path, x):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", "48000", "-ac", "2", "-i", "-", "-c:a", "pcm_f32le", path], input=x.astype("f4").tobytes(), check=True)


def mix(work, end, words, name):
    """voice over the bed, which stays at one level throughout"""
    voice, song = os.path.join(work, "voice.wav"), SONGS[name]
    n, sr = round(end * 48000), 48000
    raw = pcm(os.path.join(HERE, "audio", song["file"]), f"atempo={song['tempo']},equalizer=f=2500:t=o:w=2:g=-3")
    bed, x = np.zeros((n, 2)), round(0.012 * sr)
    for k, (src, at) in enumerate(song["parts"]):
        stop = song["parts"][k + 1][1] if k + 1 < len(song["parts"]) else end
        a, m0 = round(at * sr), round(src * sr)
        lead = x if k and m0 >= x else 0                         # 12 ms crossfade just before the bar line; a part from the track's own start needs none
        m = raw[m0 - lead:m0 + round(stop * sr) - a]
        m = m[:n - a + lead].copy()
        if lead:
            m[:x] *= np.linspace(0, 1, x)[:, None]
        if k + 1 < len(song["parts"]):
            m[-x:] *= np.linspace(1, 0, x)[:, None]
        bed[a - lead:a - lead + len(m)] += m
    tmp = os.path.join(work, "bed.wav")
    save(tmp, bed)
    lv, lb = loudness(voice), loudness(tmp)
    top = 0.44 * 10 ** ((lv + 14) / 20)                          # peaks are held on the voice alone, so the last limiter never pulls the music down
    v = pcm(voice, f"aresample=192000,alimiter=limit={top:.4f}:attack=2:release=60:level=0,aresample=48000")[:n]
    t = np.arange(n) / sr
    db = UNDER + lv - lb
    fade = np.interp(t, [end - song["fade"], end - 0.02], [1, 0])
    out = os.path.join(work, "mix.wav")
    save(out, v + bed * 10 ** (db / 20) * fade[:, None])
    return out


def master(src, dst):
    """to -14 LUFS with one steady gain and a peak limiter"""
    g = -14 - loudness(src)
    for _ in range(3):
        run("-i", src, "-af", f"volume={g:.2f}dB,aresample=192000,alimiter=limit=0.72:attack=2:release=60:level=0,aresample=48000", "-c:a", "pcm_s24le", dst)
        g += -14 - loudness(dst)
    return dst


def frame(x):
    return round(x * FPS)


def main():
    work, out = sys.argv[1:3]
    scale = float(sys.argv[sys.argv.index("--scale") + 1]) if "--scale" in sys.argv else 1.0
    song = sys.argv[sys.argv.index("--song") + 1] if "--song" in sys.argv else "tutorial"
    os.makedirs(work, exist_ok=True)
    words, place, end = timeline()
    assert sum(p[0] for p in PAGES) == len(words), (sum(p[0] for p in PAGES), len(words))
    starts = [0.0 if s[0] is None else on_beat(words[s[0]][1] - 0.10 + 1e-6) for s in SHOTS]
    words[15][1] = min(words[15][1], starts[3] + 0.05)          # the words-only screen never opens empty
    f = [frame(x) for x in starts] + [frame(end)]

    # voice with the added pauses
    fc, lab = [], []
    for k, (a, b, s) in enumerate(place):
        fc.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={b - a - 0.012:.3f}:d=0.012,"
                  f"aformat=sample_rates=48000:channel_layouts=stereo,adelay={round(s * 1000)}:all=1[a{k}]")
        lab.append(f"[a{k}]")
    src, a, b, at, g = HOOK
    fc.append(f"[1:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.005,afade=t=out:st={b - a - 0.06:.3f}:d=0.06,volume={g}dB,"
              f"aformat=sample_rates=48000:channel_layouts=stereo,adelay={round(at * 1000)}:all=1[ah]")
    lab.append("[ah]")
    fc.append("".join(lab) + f"amix=inputs={len(lab)}:normalize=0,apad=whole_dur={end},atrim=0:{end}[v]")
    run("-i", os.path.join(HERE, "audio", "vo.mp3"), "-i", os.path.join(HERE, "audio", src), "-filter_complex", ";".join(fc), "-map", "[v]", os.path.join(work, "voice.wav"))

    # picture and words, one page
    pages, i = [], 0
    for n, mark, first in PAGES:
        pages.append({"w": words[i:i + n], "m": mark, "f": first, "i": i})
        i += n
    data = {"pages": pages, "starts": starts, "lay": [s[1] for s in SHOTS], "scene": [s[2] for s in SHOTS], "end": end}
    page = open(os.path.join(HERE, "overlay.html")).read().replace("__DATA__", json.dumps(data, ensure_ascii=False))
    ov = os.path.join(HERE, "_overlay.html")
    open(ov, "w").write(page)
    fr = os.path.join(work, "ov")
    os.makedirs(fr, exist_ok=True)
    total, jobs = f[-1], 4
    cutp = [total * k // jobs for k in range(jobs + 1)]
    ps = [] if "--audio-only" in sys.argv else [subprocess.Popen(["node", os.path.join(HERE, "overlay.js"), ov, fr, str(cutp[k]), str(cutp[k + 1]), str(scale)])
          for k in range(jobs)]
    if any(p.wait() for p in ps):
        raise SystemExit("overlay render failed")
    os.replace(ov, os.path.join(work, "overlay_used.html"))
    run("-framerate", str(FPS), "-i", os.path.join(fr, "o%04d.png"), "-i", master(mix(work, end, words, song), os.path.join(work, "master.wav")), "-filter_complex",
        f"[0:v]format=gbrp,{TO709}[v];[1:a]anull[a]",
        "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "18", *TAGS, "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart", "-frames:v", str(total), out)
    print(f"{total} frames, {end:.2f} s; shots at", [round(s, 2) for s in starts])


main()
