#!/usr/bin/env python3
"""Pasco: 436 routes, 220 drivers. Stock vectors in motion, captions on the spoken words, every cut on the beat.

    python3 cut.py <work dir> <out.mp4> [--scale 0.5] [--audio-only]

script.json holds the words and the shots. With audio/vo.mp3 and audio/vo_words.json ([[word, start, end], ...]) the
picture follows the voice. Without them the word times are estimated and the draft plays music only.
"""
import json
import math
import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
# Product Launch, blacktrendmusic: 110 BPM from the first sample, last hit on bar 52. Kept out of git.
BEAT = 60 / 110
BAR = 4 * BEAT
HIT_BAR, SPLICE = 20, 16             # the bar of the video the last hit lands on, and the bar where the track jumps to its ending
SONG = {"file": "music-launch.wav", "tempo": 1, "parts": [(0, 0), ((SPLICE + 52 - HIT_BAR) * BAR, SPLICE * BAR)], "fade": 0.4}
UNDER, CLEAR = -15, -8               # the bed against the voice, in LU: under speech, and in the opening and the ending
PAUSE = 0.34                         # the shortest pause between two sentences; the next cut waits for the beat after it

TO709 = "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709"
TAGS = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]


def run(*a):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)


def parse(page):
    """"a *b c* | d" to lines of [word, marked]"""
    lines, on = [], False
    for part in page.split("|"):
        row = []
        for w in part.split():
            on = on or w.startswith("*")
            row.append([w.strip("*"), on])
            if w.endswith("*"):
                on = False
        lines.append(row)
    return lines


def estimate(sentences):
    """word times for a calm read, used until the voice exists"""
    t, res = 0.0, []
    for s in sentences:
        for w in s:
            n = 5 if w.startswith("51") else 4 if w.startswith("17") else 6 if w.startswith(("436", "273")) else 2 if w == "20" else max(1, len(re.findall(r"[aeiouy]+", re.sub(r"e$", "", w.lower().strip(".,?")))))
            d = 0.10 + 0.155 * n
            res.append([w, round(t, 3), round(t + d, 3)])
            t += d + (0.18 if w.endswith(",") else 0)
        t += 0.5
    return res


def timeline(sc):
    """every sentence starts a shot, and every shot starts on a beat"""
    lines = [[parse(p) for p in ln["pages"]] for ln in sc["lines"]]
    sent = [[w for p in ln for row in p for w, _ in row] for ln in lines]
    f = os.path.join(HERE, "audio", "vo_words.json")
    voiced = os.path.exists(f) and os.path.exists(os.path.join(HERE, "audio", "vo.mp3"))
    src = json.load(open(f)) if voiced else estimate(sent)
    n = sum(map(len, sent))
    assert len(src) == n, (len(src), n)
    place, words, shots, i, t = [], [], [], 0, sc["hook"]["seconds"] - PAUSE
    shots.append({"t": 0, "lay": "panel", "scene": sc["hook"]["scene"], "pages": []})
    hit = HIT_BAR * BAR
    for k, (ln, ws) in enumerate(zip(lines, sent)):
        a, b = src[i][1], src[i + len(ws) - 1][2]
        cut = math.ceil((t + PAUSE - 0.10) / BEAT - 1e-6) * BEAT
        s = cut + 0.10
        if k == len(lines) - 1:
            s = max(s, hit - (b - a))                           # the last word ends on the last hit
            cut = min(cut, math.floor((s - 0.10) / BEAT) * BEAT)
        lead = min(0.10, (a - src[i - 1][2]) / 2) if i else min(a, 0.10)
        tail = min(0.16, (src[i + len(ws)][1] - b) / 2) if i + len(ws) < n else 0.4
        place.append((a - lead, b + tail, s - lead))
        got = [[w, round(s + x - a, 3), round(s + y - a, 3)] for w, x, y in src[i:i + len(ws)]]
        it = iter(got)
        pages = [[[[w, next(it)[1], m] for w, m in row] for row in p] for p in ln]
        L = sc["lines"][k]
        sh = {"t": cut, "lay": L["lay"], "scene": L["scene"], "pages": pages}
        if "tag" in L:
            sh["tag"] = [L["tag"][0], got[L["tag"][1]][1]]
        if L["lay"] in ("type", "navy"):
            pages[0][0][0][1] = min(pages[0][0][0][1], cut + 0.05)
        shots.append(sh)
        words += got
        i += len(ws)
        t = s + b - a
    return words, place, shots, hit, voiced


def loudness(path):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(e[e.rindex("I:") + 2:].split()[0])


def pcm(path, af="anull"):
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-af", af, "-ar", "48000", "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, "f4").reshape(-1, 2).astype(float)


def save(path, x):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", "48000", "-ac", "2", "-i", "-", "-c:a", "pcm_f32le", path], input=x.astype("f4").tobytes(), check=True)


def build_bed(work, end):
    """the track, cut to length on bar lines"""
    song = SONG
    n, sr = round(end * 48000), 48000
    raw = pcm(os.path.join(HERE, "audio", song["file"]), f"atempo={song['tempo']},equalizer=f=2500:t=o:w=2:g=-3")
    bed, x = np.zeros((n, 2)), round(0.012 * sr)
    for k, (src, at) in enumerate(song["parts"]):
        stop = song["parts"][k + 1][1] if k + 1 < len(song["parts"]) else end
        a, m0 = round(at * sr), round(src * sr)
        lead = x if k else 0                                     # 12 ms crossfade just before the bar line
        m = raw[m0 - lead:m0 + round(stop * sr) - a]
        m = m[:n - a + lead].copy()
        if k:
            m[:x] *= np.linspace(0, 1, x)[:, None]
        if k + 1 < len(song["parts"]):
            m[-x:] *= np.linspace(1, 0, x)[:, None]
        bed[a - lead:a - lead + len(m)] += m
    tmp = os.path.join(work, "bed.wav")
    save(tmp, bed)
    return tmp, bed


def bed_only(work, end):
    tmp, bed = build_bed(work, end)
    t = np.arange(len(bed)) / 48000
    save(tmp, bed * np.interp(t, [end - SONG["fade"], end - 0.02], [1, 0])[:, None])
    return tmp


def mix(work, end, words, hit):
    """voice over the bed: the level follows the script, so the music never pumps between words"""
    voice, song = os.path.join(work, "voice.wav"), SONG
    tmp, bed = build_bed(work, end)
    n, sr = len(bed), 48000
    v, lv, lb = pcm(voice)[:n], loudness(voice), loudness(tmp)
    a, z = words[0][1], words[-1][2]
    t = np.arange(n) / sr
    db = np.interp(t, [a - 0.30, a - 0.02, hit - 0.10, hit, max(z, hit + 0.02), max(z, hit + 0.02) + 0.35], [CLEAR, UNDER, UNDER, UNDER + 3, UNDER + 3, CLEAR]) + lv - lb
    fade = np.interp(t, [end - song["fade"], end - 0.02], [1, 0])
    out = os.path.join(work, "mix.wav")
    save(out, v + bed * (10 ** (db / 20) * fade)[:, None])
    return out


def master(src, dst):
    """to -14 LUFS with one steady gain and a peak limiter"""
    g = -14 - loudness(src)
    for _ in range(3):
        run("-i", src, "-af", f"volume={g:.2f}dB,aresample=192000,alimiter=limit=0.72:attack=2:release=60:level=0,aresample=48000", "-c:a", "pcm_s24le", dst)
        g += -14 - loudness(dst)
    return dst


def main():
    work, out = sys.argv[1:3]
    scale = float(sys.argv[sys.argv.index("--scale") + 1]) if "--scale" in sys.argv else 1.0
    os.makedirs(work, exist_ok=True)
    sc = json.load(open(os.path.join(HERE, "script.json")))
    words, place, shots, hit, voiced = timeline(sc)
    end = round((hit + 4 * BEAT) * FPS) / FPS
    print("voice ends %.2f, last hit %.2f, end %.2f, %d words%s" % (words[-1][2], hit, end, len(words), "" if voiced else " (estimated times, no voice)"))
    print("shots:", *["%.2f %s" % (s["t"], s["scene"]) for s in shots])

    vo, voice = os.path.join(HERE, "audio", "vo.mp3"), os.path.join(work, "voice.wav")
    if voiced:
        fc = [f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={b - a - 0.02:.3f}:d=0.02,"
              f"aformat=sample_rates=48000:channel_layouts=stereo,adelay={round(s * 1000)}:all=1[a{k}]" for k, (a, b, s) in enumerate(place)]
        fc.append("".join(f"[a{k}]" for k in range(len(place))) + f"amix=inputs={len(place)}:normalize=0,apad=whole_dur={end},atrim=0:{end}[v]")
        run("-i", vo, "-filter_complex", ";".join(fc), "-map", "[v]", voice)
        sound = mix(work, end, words, hit)
    else:
        sound = bed_only(work, end)
    sound = master(sound, os.path.join(work, "master.wav"))

    said = {}
    for s in shots:                                             # moments the picture waits for
        m = [w for p in s["pages"] for row in p for w in row]
        key = {"twenty": "20", "third": "17,000", "routes": "273.", "parked": "drivers?"}.get(s["scene"])
        if key:
            said[s["scene"]] = round(next(w[1] for w in m if w[0] == key) - s["t"], 3)
    el, n = [], 0
    for row in (parse(x)[0] for x in sc["end_line"]):
        el.append([[w, (n + j) * 0.5, m] for j, (w, m) in enumerate(row)])
        n += len(row)
    data = {"shots": shots, "end": end, "hit": hit, "beat": BEAT, "said": said, "end_line": el}
    ov = os.path.join(HERE, "_overlay.html")
    open(ov, "w").write(open(os.path.join(HERE, "overlay.html")).read().replace("__DATA__", json.dumps(data, ensure_ascii=False)))
    fr = os.path.join(work, "ov")
    os.makedirs(fr, exist_ok=True)
    total, jobs = round(end * FPS), 4
    cp = [total * k // jobs for k in range(jobs + 1)]
    ps = [] if "--audio-only" in sys.argv else [subprocess.Popen(["node", os.path.join(HERE, "overlay.js"), ov, fr, str(cp[k]), str(cp[k + 1]), str(scale)]) for k in range(jobs)]
    if any([p.wait() for p in ps]):
        raise SystemExit("overlay render failed")
    os.replace(ov, os.path.join(work, "overlay_used.html"))
    run("-framerate", str(FPS), "-i", os.path.join(fr, "o%04d.png"), "-i", sound, "-filter_complex", f"[0:v]format=gbrp,{TO709}[v]",
        "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-crf", "18", *TAGS, "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-frames:v", str(total), out)
    print(total, "frames")


main()
