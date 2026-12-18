# Pasco County Schools: "436 routes. 220 drivers." (low-res draft, music only)

`pasco-436-routes_draft_540x960_music.mp4` is the draft to watch. It is the approved
storyboard (`storyboards/pasco-436-routes/`) cut to music, with no voiceover
(approver, 2026-12-17).

- 540 × 960 at 30 fps, 57 s (paced for reading, about 2 words a second at most 2.5; the limit is 58 s), 1,710 frames, H.264, AAC 192k at 48 kHz.
- The cut is the 47.4 s version the approver sent back. Every shot cut has moved to the
  nearest beat of a 120 BPM track (a 0.5 s beat, 15 frames), so the timing changed by
  0.2 s at most. `beat_grid.json` holds the tempo and the shot times.
- Each caption page starts on a beat and holds at least two beats (one second). Its words
  appear one by one: every 8th note, or every 16th when that would take more than half the
  page. Text changes by opacity only, so nothing reflows or bounces.
- Counts land with their words. 77.5 reaches 111.3 as "111.3" appears in the caption, and
  436 reaches 273 as "273" appears, with that caption moving one word a beat. The GPS
  markers step once a beat.
- The opening frame centres the BusPlanner and Pasco County Schools logos, with the rule
  between them, as one lockup on x 540.
- The music:
  - The groove is already running on frame 0.
  - The lift (16th hats, a second kick) comes in at 3 s.
  - On the silent beat (23.5 to 26 s), the drums drop out under a held chord.
  - The drop lands on "So they rebuilt" at 22 s.
  - New chords come in at 11.5, 30 and 41 s.
  - It lands on the home chord and fades under the end card.
  - The mix is -14.1 LUFS, with a true peak of -1.6 dBTP. There are no sound effects,
    risers or booms.

`pasco-436-routes_draft_540x960.mp4` is the same picture with a silent track.
`contact_sheet.jpg` holds one frame per shot, taken at the end of the shot.

## What it is not yet

- **The music is a placeholder.** `music.py` generates it with the house generator
  (busplanner-video's `synth_music.py`, mood "bright", A minor). Claude cannot hear it.
  A person auditions it, or picks a licensed hype track to replace it. If the new track
  is not 120 BPM, change `bpm` in `beat_grid.json`, move the shot times onto its beat,
  and rebuild.
- **Illustrated scenes stand in for footage.** Footage plus product screens would be 73%
  filmed; drawn, screens alone are 41%. The approver signed off on the illustrated
  version.
- **The Pasco County Schools logo** needs the district's written OK before anything is
  published. The final also needs a logo file at least 500 px tall (the current one is
  481 × 100).
- **The final build** runs in the house Remotion template on the owner's machine, at
  1080 × 1920.

## Open question for the owner

Captions that appear word by word are a change to the house template, where a caption
page appears whole. This draft shows them so the approver can judge them in motion. The
final build needs the owner's OK before the template changes.

## Rebuild

```bash
python3 build_animatic.py
```

```bash
node layout_check.js animatic.html
```

```bash
node render.js animatic.html /path/to/frames --workers 4
```

```bash
ffmpeg -framerate 30 -i /path/to/frames/%05d.jpg -f lavfi -i anullsrc=r=48000:cl=stereo -map 0:v -map 1:a -shortest -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 128k pasco-436-routes_draft_540x960.mp4
```

```bash
python3 music.py --silent pasco-436-routes_draft_540x960.mp4 --out pasco-436-routes_draft_540x960_music.mp4
```

- `build_animatic.py` reads the storyboard's scenes and adds the camera and counter hooks.
  It then inlines `beat_grid.json`, appends `timeline.js` (caption pages, motion), and
  writes `animatic.html`.
- `timeline.js` refuses to build if a shot starts off the beat or a caption page would
  hold under one second.
- `layout_check.js` samples every beat at its start, its end and each caption page. It
  fails if a graphic comes within 64 px of text, or if text leaves the safe zone (y 192
  to 1440).
- `render.js` draws each frame in Playwright's Chromium and saves it as a JPEG.
  Pass `--width 1080` for a full-size frame check.
- `music.py` checks that every shot cut is on the beat. It then writes the bed and puts it
  on a copy of the silent draft. `synth_music.py` stops if a section starts more than one
  frame off its beat.
