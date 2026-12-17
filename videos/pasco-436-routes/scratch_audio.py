#!/usr/bin/env python3
"""Scratch voice and placeholder music for the Pasco Short draft.

Both are stand-ins for timing review, never the final sound:
- the voice is ffmpeg's built-in flite synthesizer (voice "slt"), one sentence per shot, fitted to the
  shot's caption window so each line starts when its first caption page appears. The final voice is the
  "For the voice generator" script read in ElevenLabs by a person, or a human voice.
- the music is the house placeholder bed (busplanner-video scripts/synth_music.py): original, computed from
  sines and noise, no samples, nothing downloaded. A person picks the final track.

The bed sits about 10 LU under the voice between lines and is ducked a further 8 dB while the voice speaks,
so it is about 18 dB under the voice during speech. The mix is normalised to -14 LUFS, true peak -1 dBTP.

    python3 scratch_audio.py --video pasco-436-routes_draft_540x960.mp4 --work /tmp/audio \
        --out pasco-436-routes_draft_540x960_voice-music.mp4
"""
import argparse, glob, json, os, re, subprocess, sys, wave
import numpy as np

SR = 48000
DUR = 47.4
# One sentence per shot: (shot start, shot end, spoken text). The captions show the same words with digits.
LINES = [
    (0.0, 3.0, "Four hundred thirty-six bus routes. Two hundred twenty drivers."),
    (3.0, 5.6, "That was Pasco County Schools' reality."),
    (5.6, 11.4, "The data showed some buses stopping twenty times in one neighborhood, where three stops would do."),
    (11.4, 15.4, "Then GPS showed something bigger. Of fifty-one thousand five hundred twenty-five eligible students,"),
    (15.4, 19.8, "seventeen thousand seven hundred thirteen weren't riding the bus at all."),
    (22.0, 25.2, "So they rebuilt the plan around who actually rides."),
    (25.2, 30.0, "Average load went from seventy-seven point five to one hundred eleven point three students per bus."),
    (30.0, 35.4, "Routes dropped from four hundred thirty-six to two hundred seventy-three. That's one hundred sixty-three fewer."),
    (35.4, 38.0, "They did it mid-year, over winter break."),
    (38.0, 40.8, "When students came back in January, it worked."),
    (40.8, 42.6, "Short on drivers?"),
    (42.6, 45.4, "The answer might already be in your data."),
]
# Music sections start on cuts that land on a 100 BPM beat (0.6 s): the GPS reveal, the silent beat,
# the results, the roll-out and the question.
MUSIC = {"bpm": 100, "key": "F major", "mood": "warm", "duration": DUR, "cuts": [11.4, 19.8, 25.2, 35.4, 40.8],
         "seed": 7, "target_lufs": -18, "peak_db": -1.5, "fade_out": 1.5, "snap": "beat", "voice_pocket": True}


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


def speak(text, path, tempo=1.0):
    txt = path + ".txt"
    open(txt, "w").write(text)
    trim = ("silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
            "silenceremove=start_periods=1:start_threshold=-50dB,areverse")
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", f"flite=textfile={txt}:voice=slt",
         "-af", f"{trim},atempo={tempo:.4f},aresample={SR}", "-ac", "1", "-c:a", "pcm_s16le", path])
    return read_wav(path)[:, 0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True, help="the silent draft mp4")
    ap.add_argument("--work", required=True, help="a scratch folder for the stems")
    ap.add_argument("--out", required=True, help="the draft with voice and music")
    ap.add_argument("--synth", default=None, help="path to synth_music.py")
    a = ap.parse_args()
    os.makedirs(a.work, exist_ok=True)

    # voice: each sentence fitted to its shot's caption window [start + 0.1, end - 0.25]
    # A line that cannot fit at up to 1.4x runs on into the next shot, and the next line starts 0.12 s after it.
    vo = np.zeros(int(DUR * SR))
    report, prev_end = [], 0.0
    for i, (t0, t1, text) in enumerate(LINES):
        lo, hi = t0 + (0.15 if i == 0 else 0.1), t1 - 0.25
        start = max(lo, prev_end + 0.12)
        nat = speak(text, f"{a.work}/vo{i:02d}_nat.wav")
        d = len(nat) / SR
        tempo = min(max(d / (hi - start), 0.92), 1.4)
        clip = speak(text, f"{a.work}/vo{i:02d}.wav", tempo) if abs(tempo - 1) > 1e-3 else nat
        s = int(start * SR)
        vo[s:s + len(clip)] += clip[:len(vo) - s]
        prev_end = start + len(clip) / SR
        report.append({"shot_window": [t0, t1], "start": round(start, 2), "late_by": round(start - lo, 2),
                       "end": round(prev_end, 2), "over_by": round(max(0, prev_end - hi), 2),
                       "natural_s": round(d, 2), "tempo": round(tempo, 3)})
    write_wav(f"{a.work}/vo.wav", vo[:, None])

    # music: the house placeholder bed
    synth = a.synth or sorted(glob.glob("/root/.claude/plugins/synced/*/busplanner-video/skills/busplanner-video/scripts/synth_music.py"))[0]
    cfg = dict(MUSIC, out=f"{a.work}/bed.wav")
    json.dump(cfg, open(f"{a.work}/music.json", "w"), indent=1)
    r = run([sys.executable, synth, "--config", f"{a.work}/music.json"])
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", f"{a.work}/bed.wav", "-af", f"aresample={SR}",
         "-c:a", "pcm_s16le", f"{a.work}/bed48.wav"])
    bed = read_wav(f"{a.work}/bed48.wav")
    if bed.shape[1] == 1:
        bed = np.repeat(bed, 2, axis=1)
    bed = np.pad(bed, ((0, max(0, len(vo) - len(bed))), (0, 0)))[:len(vo)]

    # levels: bed 10 LU under the voice, ducked 8 dB more while the voice speaks
    lv, lb = float(measure(f"{a.work}/vo.wav")["input_i"]), float(measure(f"{a.work}/bed48.wav")["input_i"])
    base = 10 ** ((lv - 10 - lb) / 20)
    env = np.abs(vo)
    win = int(.02 * SR)
    env = np.maximum.reduceat(env, np.arange(0, len(env), win))
    act = (env > 10 ** (-40 / 20)).astype(float)
    # hold 250 ms after speech, 120 ms lead before it, then smooth to ramps
    k = int(.25 / .02); act = np.convolve(act, np.ones(k), "full")[:len(act)] > 0
    lead = int(.12 / .02); act = np.convolve(act[::-1].astype(float), np.ones(lead), "full")[:len(act)][::-1] > 0
    g = np.repeat(np.where(act, 10 ** (-8 / 20), 1.0), win)[:len(vo)]
    sm = int(.08 * SR); g = np.convolve(g, np.ones(sm) / sm, "same")
    mix = bed * (base * g)[:, None] + vo[:, None]
    write_wav(f"{a.work}/mix_raw.wav", mix)

    # loudness: two-pass loudnorm to -14 LUFS, true peak -1 dBTP
    m = measure(f"{a.work}/mix_raw.wav")
    ln = (f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", f"{a.work}/mix_raw.wav", "-af",
         f"{ln},aresample={SR}", "-c:a", "pcm_s16le", f"{a.work}/mix.wav"])
    fin = measure(f"{a.work}/mix.wav")

    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", a.video, "-i", f"{a.work}/mix.wav",
         "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest",
         "-movflags", "+faststart", a.out])
    out = {"voice_lufs": lv, "bed_lufs_raw": lb, "bed_gain_db": round(20 * np.log10(base), 2),
           "mix_lufs": float(fin["input_i"]), "mix_true_peak": float(fin["input_tp"]), "lines": report,
           "music_report": r.stdout.strip().splitlines()[-6:]}
    json.dump(out, open(f"{a.work}/audio_report.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
