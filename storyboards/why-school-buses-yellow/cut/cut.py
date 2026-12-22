#!/usr/bin/env python3
"""Video 3, footage cut: real stock clips, the ElevenLabs voice, captions on the spoken words.

    python3 cut.py <clips dir> <work dir> <out.mp4> [--scale 0.5]

<clips dir> holds <stock id>.mp4 for every id in SHOTS (watermarked previews for a draft, licensed files for the final).
Everything is laid out at 1080 x 1920; --scale 0.5 gives the 540 x 960 draft.
"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
PIC = 1180                      # picture height over the word panel
BAND = 1476                     # the yellow band under the words

# voice pieces: source in, source out, silence added before (cuts fall inside the recorded pauses)
VOICE = [(0.0, 1.30, 1.9), (1.36, 4.95, 0.30), (5.10, 12.75, 0.40), (12.90, 17.55, 0.40), (17.70, 23.20, 0.45),
         (23.27, 24.15, 0.40), (24.25, 28.25, 0.40), (28.40, 35.05, 0.45), (35.20, 39.10, 0.45),
         (39.20, 40.60, 0.50), (40.70, 42.90, 0.35)]
TAIL = 2.2

# caption pages: words on the page, words marked yellow, words on the first line
PAGES = [(3, None, 3), (8, (5, 6), 5), (4, (2, 4), 2), (4, None, 4), (2, None, 2), (2, None, 2), (3, (1, 3), 3), (3, (1, 3), 3),
         (6, (3, 6), 3), (4, None, 4), (6, (3, 6), 3), (7, (5, 7), 4), (5, (3, 5), 3), (3, (1, 3), 3),
         (2, (1, 2), 2), (5, None, 2), (3, (1, 3), 1), (6, (3, 6), 3), (4, None, 2), (2, (1, 2), 2),
         (4, (1, 4), 2), (7, (6, 7), 4), (4, None, 4), (6, None, 6)]

# shots: the word that starts it, stock id, in point, layout, zoom, x and y of the crop (0 to 1; a pair pans), look
#   panel: picture on top, words below.  full: picture fills the frame, words on a card.  type: words only.  end: end card
SHOTS = [(None, "5848221", 3.4, "panel", 1.0, (0.64, 0.45), 0.5, ""),
         (3, "7000620", 1.0, "panel", 1.0, 0.25, 0.5, "bw"),
         (11, "7000620", 5.0, "panel", 1.45, 0.75, 0.55, "bw"),
         (15, None, 0, "type", 1, 0, 0, ""),
         (23, "4340993", 3.0, "panel", 1.0, 0.18, 0.5, ""),
         (29, "4382192", 4.2, "panel", 1.0, 0.28, 0.5, ""),
         (35, "4656494", 1.6, "panel", 1.0, 0.72, 0.5, ""),
         (45, "1672370", 8.8, "panel", 1.0, 0.45, 0.5, ""),
         (52, "1815863", 2.3, "panel", 1.5, (0.60, 0.88), 0.62, ""),
         (57, "108698", 10.2, "panel", 1.0, 0.52, 0.5, ""),
         (60, "7196150", 3.6, "full", 1.0, 0.45, 0.5, ""),
         (67, "7196011", 8.3, "full", 1.0, 0.5, 0.5, ""),
         (70, "1355806", 0.6, "panel", 1.0, 0.7, 0.5, ""),
         (76, "2369452", 0.5, "panel", 1.0, 0.95, 0.5, ""),
         (82, "1482376", 7.2, "panel", 1.0, 0.45, 0.5, ""),
         (86, "2875987", 6.0, "panel", 1.0, 0.35, 0.5, ""),
         (93, "1482309", 5.0, "end", 1.0, 0.62, 0.5, "")]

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


def frame(x):
    return round(x * FPS)


def main():
    clips, work, out = sys.argv[1:4]
    scale = float(sys.argv[sys.argv.index("--scale") + 1]) if "--scale" in sys.argv else 1.0
    os.makedirs(work, exist_ok=True)
    words, place, end = timeline()
    assert sum(p[0] for p in PAGES) == len(words), (sum(p[0] for p in PAGES), len(words))
    starts = [0.0 if s[0] is None else max(0, words[s[0]][1] - 0.10) for s in SHOTS]
    f = [frame(x) for x in starts] + [frame(end)]
    W, H = int(1080 * scale), int(1920 * scale)

    def shot(i):
        _, clip, tin, lay, z, cx, cy, look = SHOTS[i]
        n, dst = f[i + 1] - f[i], os.path.join(work, f"s{i:02d}.mp4")
        enc = ["-an", "-r", str(FPS), "-frames:v", str(n), "-c:v", "libx264", "-crf", "14", *TAGS, dst]
        if lay == "type":
            return run("-f", "lavfi", "-i", f"color=c=0xFCBA30:s={W}x{H}:r={FPS},format=gbrp", "-vf", TO709, *enc)
        ph = {"panel": PIC, "full": 1920, "end": 1010}[lay]
        ph = int(ph * scale) // 2 * 2
        pw = W
        pan = cx if not isinstance(cx, tuple) else f"({cx[0]}+({cx[1] - cx[0]:.3f})*min(t/{n / FPS:.3f}\\,1))"
        vf = [f"fps={FPS}", f"scale={int(pw * z)}:{int(ph * z)}:force_original_aspect_ratio=increase:flags=lanczos",
              f"crop={pw}:{ph}:(iw-ow)*{pan}:(ih-oh)*{cy}", "format=gbrp"]
        if look == "bw":
            vf.append("format=yuv444p,hue=s=0,eq=contrast=1.12:brightness=0.03,format=gbrp")
        y = H - ph if lay == "end" else 0
        vf += ["setsar=1", f"pad={W}:{H}:0:{y}:color=0xFFF8EA",
               *([f"drawbox=x=0:y={int(BAND * scale)}:w=iw:h=ih:color=0xFCBA30:t=fill"] if lay == "panel" else []), "tpad=stop_mode=clone:stop_duration=3", TO709]
        run("-ss", str(tin), "-i", os.path.join(clips, clip + ".mp4"), "-vf", ",".join(vf), *enc)

    with ThreadPoolExecutor(4) as ex:
        list(ex.map(shot, range(len(SHOTS))))
    with open(os.path.join(work, "list.txt"), "w") as fh:
        fh.writelines(f"file 's{i:02d}.mp4'\n" for i in range(len(SHOTS)))
    run("-f", "concat", "-safe", "0", "-i", os.path.join(work, "list.txt"), "-c", "copy", os.path.join(work, "pic.mp4"))

    # voice with the added pauses
    fc, lab = [], []
    for k, (a, b, s) in enumerate(place):
        fc.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={b - a - 0.012:.3f}:d=0.012,"
                  f"aformat=sample_rates=48000:channel_layouts=stereo,adelay={round(s * 1000)}:all=1[a{k}]")
        lab.append(f"[a{k}]")
    fc.append("".join(lab) + f"amix=inputs={len(lab)}:normalize=0,apad=whole_dur={end},atrim=0:{end}[v]")
    run("-i", os.path.join(HERE, "audio", "vo.mp3"), "-filter_complex", ";".join(fc), "-map", "[v]", os.path.join(work, "voice.wav"))

    # words overlay
    pages, i = [], 0
    for n, mark, first in PAGES:
        pages.append({"w": words[i:i + n], "m": mark, "f": first, "i": i})
        i += n
    data = {"pages": pages, "starts": starts, "lay": [s[3] for s in SHOTS], "end": end}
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
    run("-i", os.path.join(work, "pic.mp4"), "-framerate", str(FPS), "-i", os.path.join(fr, "o%04d.png"),
        "-i", os.path.join(work, "voice.wav"), "-filter_complex",
        f"[0:v]scale=in_color_matrix=bt709,format=gbrp[p];[p][1:v]overlay=format=gbrp,{TO709}[v];[2:a]loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000[a]",
        "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "18", *TAGS, "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart", "-frames:v", str(total), out)
    print(f"{total} frames, {end:.2f} s; shots at", [round(s, 2) for s in starts])


main()
