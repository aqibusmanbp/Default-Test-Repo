#!/usr/bin/env python3
"""Voice-timed draft for the Pasco Short: a slow scratch voice with pauses, the timing it implies, and a mix.

    python3 scratch_audio.py timing --work /tmp/audio            voice stems + voice_timing.json (shots, pages)
    python3 scratch_audio.py mix --work /tmp/audio --video silent.mp4 --out with-voice-music.mp4

timing: every caption page is spoken as its own phrase by ffmpeg's built-in flite synthesizer (voice "slt"),
slowed to TEMPO. Pauses: GAP_COMMA after a phrase that runs on, GAP_SENT after a sentence, a lead-in at the start
of each shot and a tail before each cut; every page holds at least MIN_PAGE seconds. Each cut is then moved later,
never earlier, to the next beat of BPM, so the music changes on the picture. The end card starts 0.1 s before the
voice ends and holds END_HOLD after it (the house end card). The result is written to voice_timing.json, which
build_animatic.py hands to timeline.js, so the captions appear word by word as each phrase is spoken.

mix: the house placeholder bed (busplanner-video scripts/synth_music.py, original, nothing downloaded) at BPM,
with sections on the story's turns; about 10 LU under the voice between lines and ducked 8 dB more while the voice
speaks; the mix normalised to -14 LUFS, true peak -1 dBTP; muxed onto the silent draft.

Both sounds are stand-ins for timing review. The final voice is the "For the voice generator" script read by a
person in ElevenLabs, or a human voice; the final track is picked by a person.
"""
import argparse, glob, json, math, os, pathlib, subprocess, sys, wave
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
SR, FPS = 48000, 30
TEMPO = 0.9           # the synthesizer's natural pace is about 165 words a minute; this is about 150, a calm read
GAP_COMMA, GAP_SENT = 0.3, 0.6
LEAD, LEAD_HOOK = 0.3, 0.5
TAIL_COMMA, TAIL_SENT = 0.25, 0.45
PAGE_LEAD, CAP_OFF, MIN_PAGE = 0.12, 0.15, 1.0
SILENT_HOLD, END_HOLD = 2.6, 2.0
BPM = 100
BEAT = 60 / BPM

# (caption page as shown, what the voice says). Shot 1 is the hook: spoken, no caption pages.
SHOTS = [
    {"id": 1, "kind": "hook", "pages": [(None, "Four hundred thirty-six bus routes."), (None, "Two hundred twenty drivers.")]},
    {"id": 2, "pages": [("That *was*", "That was,"), ("Pasco County Schools’ *reality*.", "Pasco County Schools' reality.")]},
    {"id": 3, "pages": [("The *data* showed some buses", "The data showed some buses,"), ("stopping *20 times*", "stopping twenty times,"),
                        ("in *one neighborhood*,", "in one neighborhood,"), ("where *3 stops* would do.", "where three stops would do.")]},
    {"id": 4, "pages": [("Then GPS showed something *bigger*.", "Then GPS showed something bigger."),
                        ("Of *51,525*", "Of fifty-one thousand five hundred twenty-five,"), ("*eligible students*,", "eligible students,")]},
    {"id": 5, "pages": [("*17,713* weren’t riding the bus at all.", "seventeen thousand seven hundred thirteen weren't riding the bus at all.")]},
    {"id": 6, "kind": "silent"},
    {"id": 7, "pages": [("So they *rebuilt*", "So they rebuilt,"), ("the plan around who *actually rides*.", "the plan around who actually rides.")]},
    {"id": 8, "pages": [("*Average load* went", "Average load went,"), ("from *77.5*", "from seventy-seven point five,"),
                        ("to *111.3* students per bus.", "to one hundred eleven point three students per bus.")]},
    {"id": 9, "pages": [("Routes *dropped*", "Routes dropped,"), ("from 436 to *273*.", "from four hundred thirty-six to two hundred seventy-three."),
                        ("That’s *163 fewer*.", "That's one hundred sixty-three fewer.")]},
    {"id": 10, "pages": [("They did it *mid-year*,", "They did it mid-year,"), ("over *winter break*.", "over winter break.")]},
    {"id": 11, "pages": [("When *students*", "When students,"), ("came back in January, it *worked*.", "came back in January, it worked.")]},
    {"id": 12, "pages": [("Short on *drivers*?", "Short on drivers?")]},
    {"id": 13, "pages": [("The *answer* might already be", "The answer might already be,"), ("in *your data*.", "in your data.")]},
    {"id": 14, "kind": "end"},
]
MUSIC_TURNS = [4, 6, 8, 10, 12]   # music sections start on these shots: GPS, the silent beat, results, roll-out, the question


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"failed: {' '.join(cmd)}\n{r.stderr[-2000:]}")
    return r


def read_wav(p):
    with wave.open(p) as w:
        n, ch, sw, sr = w.getnframes(), w.getnchannels(), w.getsampwidth(), w.getframerate()
        a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float64) / 32768
    assert sr == SR and sw == 2, (p, sr, sw)
    return a.reshape(-1, ch)


def write_wav(p, a):
    a = np.clip(a, -1, 1)
    with wave.open(p, "wb") as w:
        w.setnchannels(a.shape[1]); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((a * 32767).astype("<i2").tobytes())


def measure(p):
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "loudnorm=print_format=json", "-f", "null", "-"])
    return json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])


def speak(text, path):
    txt = path + ".txt"
    open(txt, "w").write(text)
    trim = ("silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
            "silenceremove=start_periods=1:start_threshold=-50dB,areverse")
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", f"flite=textfile={txt}:voice=slt",
         "-af", f"{trim},atempo={TEMPO},aresample={SR}", "-ac", "1", "-c:a", "pcm_s16le", path])
    return read_wav(path)[:, 0]


def on_beat(t):
    return round(math.ceil(t / BEAT - 1e-6) * BEAT, 4)


def fr(t):
    return round(round(t * FPS) / FPS, 4)


def timing(a):
    os.makedirs(a.work, exist_ok=True)
    clips, words = {}, 0
    for sh in SHOTS:
        for j, (_, say) in enumerate(sh.get("pages", [])):
            clips[(sh["id"], j)] = speak(say, f"{a.work}/vo_{sh['id']:02d}_{j}.wav")
            words += len(say.split())
    shots, pages, lines, t0 = [], {}, [], 0.0
    for sh in SHOTS:
        sid, kind = sh["id"], sh.get("kind", "voice")
        if kind == "silent":
            t1 = on_beat(t0 + SILENT_HOLD)
            shots.append([fr(t0), fr(t1)]); t0 = t1; continue
        if kind == "end":
            shots.append([fr(t0), fr(t0 + 0.1 + END_HOLD)]); break
        lead = LEAD_HOOK if kind == "hook" else LEAD
        for attempt in range(2):            # the second pass only moves shot 13's speech so the end card lands on a beat
            c, P = t0 + lead, []
            for j, (cap, say) in enumerate(sh["pages"]):
                d = len(clips[(sid, j)]) / SR
                s = max(t0, c - PAGE_LEAD)
                P.append({"txt": cap, "say": say, "s": s, "v": c, "d": d})
                c += d
                if j + 1 < len(sh["pages"]):
                    c = max(c + (GAP_SENT if say[-1] in ".?" else GAP_COMMA), s + MIN_PAGE + PAGE_LEAD)
            voice_end = c
            if sid == 13:                    # the end card starts 0.1 s before the voice ends, on a beat,
                want = max(voice_end - 0.1, P[-1]["s"] + MIN_PAGE)   # unless the last page needs longer to read
                t1 = on_beat(want)
                if attempt == 0 and abs(t1 - want) > 1e-6 and want == voice_end - 0.1:
                    lead += t1 - want; continue
                t1 = t1 if want > voice_end - 0.1 else want
            else:
                t1 = on_beat(max(voice_end + (TAIL_SENT if sh["pages"][-1][1][-1] in ".?" else TAIL_COMMA),
                                 P[-1]["s"] + MIN_PAGE + CAP_OFF))
            break
        for j, p in enumerate(P):
            p["e"] = P[j + 1]["s"] if j + 1 < len(P) else t1 - CAP_OFF
            for k in ("s", "v", "d", "e"):
                p[k] = round(p[k], 4)
        lines += [(p["v"], (sid, j)) for j, p in enumerate(P)]
        if kind != "hook":
            pages[f"P{sid}"] = [{k: p[k] for k in ("txt", "s", "e", "v", "d")} for p in P]
        shots.append([fr(t0), fr(t1)]); t0 = t1
    dur = shots[-1][1]
    vo = np.zeros(int(round(dur * SR)) + SR)
    for v, key in lines:
        cl, s = clips[key], int(round(v * SR))
        vo[s:s + len(cl)] += cl
    vo = vo[:int(round(dur * SR))]
    write_wav(f"{a.work}/vo.wav", vo[:, None])
    speech = sum(len(c) for c in clips.values()) / SR
    vt = {"note": "Written by scratch_audio.py timing from the scratch voice; read by timeline.js.",
          "FPS": FPS, "DUR": dur, "BPM": BPM, "tempo": TEMPO, "shots": shots, "pages": pages,
          "voice_end": round(max(v + clips[k].shape[0] / SR for v, k in lines), 4), "speech_seconds": round(speech, 2),
          "words_per_minute_spoken": round(words / speech * 60)}
    (HERE / "voice_timing.json").write_text(json.dumps(vt, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: vt[k] for k in ("DUR", "voice_end", "speech_seconds", "words_per_minute_spoken", "shots")}))


def mix(a):
    vt = json.loads((HERE / "voice_timing.json").read_text(encoding="utf-8"))
    dur = vt["DUR"]
    vo = read_wav(f"{a.work}/vo.wav")[:, 0]
    synth = a.synth or sorted(glob.glob("/root/.claude/plugins/synced/*/busplanner-video/skills/busplanner-video/scripts/synth_music.py"))[0]
    cuts = [vt["shots"][i - 1][0] for i in MUSIC_TURNS]
    cfg = {"bpm": BPM, "key": "F major", "mood": "warm", "duration": dur, "cuts": cuts, "seed": 7, "target_lufs": -18,
           "peak_db": -1.5, "fade_out": 1.5, "snap": "beat", "voice_pocket": True, "out": f"{a.work}/bed.wav"}
    json.dump(cfg, open(f"{a.work}/music.json", "w"), indent=1)
    r = run([sys.executable, synth, "--config", f"{a.work}/music.json"])
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", f"{a.work}/bed.wav", "-af", f"aresample={SR}",
         "-c:a", "pcm_s16le", f"{a.work}/bed48.wav"])
    bed = read_wav(f"{a.work}/bed48.wav")
    if bed.shape[1] == 1:
        bed = np.repeat(bed, 2, axis=1)
    n = len(vo)
    bed = np.pad(bed, ((0, max(0, n - len(bed))), (0, 0)))[:n]
    lv, lb = float(measure(f"{a.work}/vo.wav")["input_i"]), float(measure(f"{a.work}/bed48.wav")["input_i"])
    base = 10 ** ((lv - 10 - lb) / 20)
    win = int(.02 * SR)
    env = np.maximum.reduceat(np.abs(vo), np.arange(0, n, win))
    act = env > 10 ** (-40 / 20)
    act = np.convolve(act.astype(float), np.ones(int(.25 / .02)), "full")[:len(act)] > 0
    act = np.convolve(act[::-1].astype(float), np.ones(int(.12 / .02)), "full")[:len(act)][::-1] > 0
    g = np.repeat(np.where(act, 10 ** (-8 / 20), 1.0), win)[:n]
    sm = int(.08 * SR); g = np.convolve(g, np.ones(sm) / sm, "same")
    write_wav(f"{a.work}/mix_raw.wav", bed * (base * g)[:, None] + vo[:, None])
    m = measure(f"{a.work}/mix_raw.wav")
    ln = (f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", f"{a.work}/mix_raw.wav", "-af",
         f"{ln},aresample={SR}", "-c:a", "pcm_s16le", f"{a.work}/mix.wav"])
    fin = measure(f"{a.work}/mix.wav")
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", a.video, "-i", f"{a.work}/mix.wav",
         "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest",
         "-movflags", "+faststart", a.out])
    out = {"voice_lufs": lv, "bed_gain_db": round(20 * np.log10(base), 2), "mix_lufs": float(fin["input_i"]),
           "mix_true_peak": float(fin["input_tp"]), "music_cuts": cuts,
           "music_report": [l for l in r.stdout.splitlines() if "cut" in l.lower() or "loudness" in l.lower()][:12]}
    json.dump(out, open(f"{a.work}/audio_report.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["timing", "mix"])
    ap.add_argument("--work", required=True, help="a scratch folder for the stems")
    ap.add_argument("--video", help="mix: the silent draft mp4")
    ap.add_argument("--out", help="mix: the draft with voice and music")
    ap.add_argument("--synth", default=None, help="path to synth_music.py")
    a = ap.parse_args()
    timing(a) if a.step == "timing" else mix(a)


if __name__ == "__main__":
    main()
