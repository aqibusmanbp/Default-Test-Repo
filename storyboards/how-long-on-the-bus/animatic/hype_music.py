#!/usr/bin/env python3
"""Video 4's placeholder bed: the house synth_music.py, unchanged, with a hype arrangement (as video 3's draft).

The draft is music only, so the bed carries energy from frame 0; Claude cannot hear it, and a person picks the real
track. Sections at 120 BPM follow the cuts: 0 to 5 s hook, 5 to 8 s the question, 8 to 17 s the study, 17 to 27.5 s
45 minutes, 27.5 to 32.5 s the goal, 32.5 to 38 s merged routes (the drums drop for the breath from 35.5 s under
"Never revisited."), 38 to 43.5 s end card.

    python3 hype_music.py --config music.json --out bed.wav [--mux silent.mp4 --mux-out with-music.mp4]
"""
import os
import sys

sys.dont_write_bytecode = True   # write nothing into the skill folder
SKILL_SCRIPTS = os.environ.get("BP_VIDEO_SCRIPTS", os.path.expanduser(
    "~/.claude/plugins/synced/e5493b0a-e06e-4226-8001-89aa660892e5_c1ff31f3-4be0-4b8f-bd21-f8488594e7d8"
    "/busplanner-video/skills/busplanner-video/scripts"))
sys.path.insert(0, SKILL_SCRIPTS)
import synth_music  # noqa: E402

# groove from the first frame, a lift under the two findings, groove for the goal and the merged routes,
# and the lift again under the end card after the breath, which lands on the tonic and rings out
LEVELS = [1, 1, 2, 2, 1, 1, 2]


def levels_for(n):
    return (LEVELS + [1] * n)[:n - 1] + [2]


synth_music.levels_for = levels_for

if __name__ == "__main__":
    sys.exit(synth_music.main())
