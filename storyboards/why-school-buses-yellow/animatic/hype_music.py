#!/usr/bin/env python3
"""The animatic's placeholder bed: the house synth_music.py, unchanged, with a hype arrangement.

synth_music.py always opens on a sparse intro (level 0) and keeps the lift (level 2) for the last section. A Short
with music only needs energy from frame 0, so this wrapper sets the level of each section and leaves everything else
to the house script: the beat check on every cut, the breath before the door, the loudness and the report.

    python3 hype_music.py --config music.json --out bed.wav [--mux silent.mp4 --mux-out with-music.mp4]

Sections at 120 BPM (see the --plan-only table): 0 to 4 s hook, 4 to 9 s 1930s, 9 to 14 s the samples, 14 to 19 s
fog (the drums drop for the breath under "The catch?"), 19 to 25 s the paint, 25 to 29 s today, 29 to 33 s end card.
"""
import os
import sys

sys.dont_write_bytecode = True   # write nothing into the skill folder
SKILL_SCRIPTS = os.environ.get("BP_VIDEO_SCRIPTS", os.path.expanduser(
    "~/.claude/plugins/synced/e5493b0a-e06e-4226-8001-89aa660892e5_c1ff31f3-4be0-4b8f-bd21-f8488594e7d8"
    "/busplanner-video/skills/busplanner-video/scripts"))
sys.path.insert(0, SKILL_SCRIPTS)
import synth_music  # noqa: E402

# groove from the first frame, a lift from the fog shot and into the drop after the breath, groove for today,
# and the lift again under the end card, which lands on the tonic and rings out
LEVELS = [1, 1, 1, 2, 2, 1, 2]


def levels_for(n):
    return (LEVELS + [1] * n)[:n - 1] + [2]


synth_music.levels_for = levels_for

if __name__ == "__main__":
    sys.exit(synth_music.main())
