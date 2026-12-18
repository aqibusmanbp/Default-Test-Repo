"""Placeholder hype bed for the music-only Pasco Short, on the same beat grid as the picture (beat_grid.json).

The approver asked for no voiceover and a hype-up beat in good sync (2026-12-17). This writes an original,
deterministic bed with the house generator (busplanner-video's scripts/synth_music.py, mood "bright": saw synths,
four on the floor, 16th arpeggio) and puts it on a copy of the silent draft. Claude cannot hear it, so it is a
placeholder until a person auditions it or a licensed track replaces it; no sound effects, risers or booms.

The form follows the story, every section starting on a picture cut:
    0 to 3.5 s     the hook: the groove is already running on frame 0 (level 1)
    3.5 s          the story starts: the lift (16th hats, extra kick) comes in and stays (level 2)
    13.5 s         "Then GPS showed something bigger": new chords
    23.5 to 26 s   the silent beat, "Routes Planned for Students Not Riding": a breath, a held chord, no drums
    26 s           "So they rebuilt": the drop, new chords
    35.5 s         "Routes dropped": new chords
    48 s           "Short on drivers?" to the end card: new chords, landing on the tonic under a 1.5 s fade

    python music.py --silent pasco-436-routes_draft_540x960.mp4 --out pasco-436-routes_draft_540x960_music.mp4
"""
import argparse
import importlib.util
import json
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
GRID = json.loads((HERE / "beat_grid.json").read_text(encoding="utf-8"))
SECTION_CUTS = [3.5, 13.5, 35.5, 48.0]       # where the chords turn; the door below adds 26.0
DOOR = [25.0, 26.0]                          # with a 1.5 s breath lead: no drums from 23.5 until the drop at 26.0
BREATH_LEAD = 1.5


def load_synth():
    found = sorted(pathlib.Path("/root/.claude/plugins/synced").glob(
        "*/busplanner-video/skills/busplanner-video/scripts/synth_music.py"))
    if not found:
        sys.exit("synth_music.py (busplanner-video skill) not found")
    spec = importlib.util.spec_from_file_location("synth_music", found[-1])
    sm = importlib.util.module_from_spec(spec)
    sys.modules["synth_music"] = sm
    spec.loader.exec_module(sm)
    # A Short moves faster than the TOA films the generator was written for: a section may be one bar long (the
    # hook is 1.5 bars), and the lift runs from the first story beat to the end instead of only the last section.
    d = list(sm.plan_sections.__defaults__)
    d[1] = 1                                   # min_bars
    sm.plan_sections.__defaults__ = tuple(d)
    sm.levels_for = lambda n: [1] + [2] * (n - 1)
    return sm, found[-1]


def check_grid():
    beat, frame = 60.0 / GRID["bpm"], 1.0 / GRID["fps"]
    rows = []
    for i, (a, _) in enumerate(GRID["shots"]):
        off = round(a / beat) * beat - a
        rows.append((i + 1, a, round(off / frame, 2)))
        if abs(off) > frame + 1e-6:
            sys.exit("shot %d starts %.3f s, %.2f frames off the beat" % (i + 1, a, off / frame))
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--silent", required=True, help="the silent draft mp4")
    ap.add_argument("--out", required=True, help="the mp4 to write, with the bed on it")
    ap.add_argument("--work", default=str(pathlib.Path(tempfile.gettempdir()) / "pasco-436-music"),
                    help="where the WAV, its config and the report go (outside the repository)")
    ap.add_argument("--seed", type=int, default=11)
    a = ap.parse_args()
    work = pathlib.Path(a.work)
    work.mkdir(parents=True, exist_ok=True)

    cuts = check_grid()
    sm, path = load_synth()
    cfg = {"bpm": GRID["bpm"], "key": "A minor", "mood": "bright", "duration": GRID["dur"], "cuts": SECTION_CUTS,
           "doors": [DOOR], "breath_lead": BREATH_LEAD, "seed": a.seed, "fps": GRID["fps"], "snap": "beat",
           "target_lufs": -14.0, "peak_db": -1.5, "fade_out": 1.5, "voice_pocket": False,   # no voice to make room for
           "out": str(work / "bed.wav")}
    cfg_path = work / "music.json"
    cfg_path.write_text(json.dumps(cfg, indent=1), encoding="utf-8")
    rc = sm.main(["--config", str(cfg_path), "--report", str(work / "bed_report.json")])
    if rc not in (0, None):
        sys.exit("synth_music.py exited %s" % rc)

    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a.silent, "-i", str(work / "bed.wav"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "aresample=48000",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", a.out], check=True)
    print("generator", path)
    print("picture cuts on the beat (frames off):", ", ".join("%d@%.1f:%+.2f" % r for r in cuts))
    print("wrote", a.out)


if __name__ == "__main__":
    main()
