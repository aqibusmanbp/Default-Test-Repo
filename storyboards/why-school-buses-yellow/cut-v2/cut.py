#!/usr/bin/env python3
"""Video 3: stock vectors in motion, the ElevenLabs voice, captions on the spoken words.

    python3 prep.py <vectors dir>                      once, cuts the Freepik vectors into art/
    python3 cut.py <work dir> <out.mp4> [--scale 0.5]

Everything is laid out at 1080 x 1920; --scale 0.5 gives the 540 x 960 draft.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30

# voice pieces: source in, source out, silence added before (cuts fall inside the recorded pauses, which are kept as spoken)
VOICE = [(0.0, 1.30, 1.6), (1.36, 4.95, 0), (5.10, 12.75, 0), (12.90, 17.55, 0), (17.70, 23.20, 0), (23.27, 24.15, 0),
         (24.25, 28.25, 0), (28.40, 35.05, 0), (35.20, 39.10, 0), (39.20, 40.60, 0.10), (40.70, 42.90, 0)]
TAIL = 2.0
# music: put one licensed track at audio/music.mp3 (or .wav). It plays from MUSIC_IN, about 17 dB under the voice, up in the gaps and on the end card, and fades out.
MUSIC_IN, MUSIC_OPEN, DUCK = 0.0, -24, 0.94      # start in the track, level in the clear, how much of the duck is used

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


def timeline():
    words = json.load(open(os.path.join(HERE, "audio", "vo_words.json")))
    t, place = 0.0, []
    for a, b, gap in VOICE:
        t += gap
        place.append((a, b, t))
        t += b - a
    end = round((t + TAIL) * FPS) / FPS

    def out(x):
        for a, b, s in place:
            if a - 0.06 <= x <= b:
                return s + x - a
        raise SystemExit(f"word at {x} falls in a cut")
    return [[w, round(out(a), 3), round(out(b), 3)] for w, a, b in words], place, end


def loudness(path):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(e[e.rindex("I:") + 2:].split()[0])


def mix(work, end):
    """voice alone, or voice over the music bed when a track is there"""
    voice = os.path.join(work, "voice.wav")
    song = next((p for p in (os.path.join(HERE, "audio", "music" + x) for x in (".mp3", ".wav")) if os.path.exists(p)), None)
    if not song:
        print("no music track in audio/, voice only")
        return voice
    out = os.path.join(work, "mix.wav")
    bed, vo = MUSIC_OPEN - loudness(song), -14 - loudness(voice)
    # the voice opens the duck: fast down, slow back up, so the bed does not pump between words
    run("-i", voice, "-ss", str(MUSIC_IN), "-i", song, "-filter_complex",
        f"[0:a]volume={vo:.2f}dB,asplit[v][k];[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{end},volume={bed:.2f}dB,"
        f"afade=t=in:d=0.05,afade=t=out:st={end - 1.6:.2f}:d=1.6,apad=whole_dur={end}[m];"
        f"[m][k]sidechaincompress=threshold=0.02:ratio=20:attack=40:release=700:knee=2:makeup=1:mix={DUCK}[b];"
        "[v][b]amix=inputs=2:normalize=0[o]", "-map", "[o]", "-ar", "48000", out)
    return out


def frame(x):
    return round(x * FPS)


def main():
    work, out = sys.argv[1:3]
    scale = float(sys.argv[sys.argv.index("--scale") + 1]) if "--scale" in sys.argv else 1.0
    os.makedirs(work, exist_ok=True)
    words, place, end = timeline()
    assert sum(p[0] for p in PAGES) == len(words), (sum(p[0] for p in PAGES), len(words))
    starts = [0.0 if s[0] is None else max(0, words[s[0]][1] - 0.10) for s in SHOTS]
    f = [frame(x) for x in starts] + [frame(end)]

    # voice with the added pauses
    fc, lab = [], []
    for k, (a, b, s) in enumerate(place):
        fc.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={b - a - 0.012:.3f}:d=0.012,"
                  f"aformat=sample_rates=48000:channel_layouts=stereo,adelay={round(s * 1000)}:all=1[a{k}]")
        lab.append(f"[a{k}]")
    fc.append("".join(lab) + f"amix=inputs={len(lab)}:normalize=0,apad=whole_dur={end},atrim=0:{end}[v]")
    run("-i", os.path.join(HERE, "audio", "vo.mp3"), "-filter_complex", ";".join(fc), "-map", "[v]", os.path.join(work, "voice.wav"))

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
    ps = [subprocess.Popen(["node", os.path.join(HERE, "overlay.js"), ov, fr, str(cutp[k]), str(cutp[k + 1]), str(scale)])
          for k in range(jobs)]
    if any(p.wait() for p in ps):
        raise SystemExit("overlay render failed")
    os.replace(ov, os.path.join(work, "overlay_used.html"))
    run("-framerate", str(FPS), "-i", os.path.join(fr, "o%04d.png"), "-i", mix(work, end), "-filter_complex",
        f"[0:v]format=gbrp,{TO709}[v];[1:a]loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000[a]",
        "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "18", *TAGS, "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart", "-frames:v", str(total), out)
    print(f"{total} frames, {end:.2f} s; shots at", [round(s, 2) for s in starts])


main()
