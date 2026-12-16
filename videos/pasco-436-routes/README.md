# Pasco County Schools: "436 routes. 220 drivers." (low-res draft)

`pasco-436-routes_draft_540x960.mp4` is a low-res draft of the approved storyboard
(`storyboards/pasco-436-routes/`). Specs:

- 540 × 960 at 30 fps, 47.4 s, 1,422 frames, H.264.
- It has a silent AAC track and no voice yet.
- It follows the storyboard's 14-beat timeline.
- Captions are paged word for word to the planned voiceover.

`contact_sheet.jpg` holds a frame from every beat, taken from the encoded file.

## What it is not yet

- **No voice and no music.** The voice is generated in ElevenLabs by a person, and a
  person picks the music. Once the voice file exists, the beats and caption pages are
  re-timed to it.
- **Illustrated scenes stand in for footage.** Footage plus product screens is 40% of the
  runtime, below the house 70%. The approver signed off on the illustrated version.
- **The Pasco County Schools logo** needs the district's written OK before anything is
  published. The final also needs a logo file at least 500 px tall (the current one is
  481 × 100).
- **The final build** runs in the house Remotion template on the owner's machine,
  at 1080 × 1920.

## Rebuild

```bash
python3 build_animatic.py
```

```bash
node render.js animatic.html /path/to/frames --workers 3
```

```bash
ffmpeg -framerate 30 -i /path/to/frames/%05d.jpg -f lavfi -i anullsrc=r=48000:cl=stereo -map 0:v -map 1:a -shortest -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 128k pasco-436-routes_draft_540x960.mp4
```

- `build_animatic.py` reads the storyboard's scenes and adds the camera and counter hooks.
  It then appends `timeline.js` (beat times, caption pages, motion) and writes `animatic.html`.
- `render.js` draws each frame in Playwright's Chromium and saves it as a JPEG.
  Pass `--width 1080` for a full-size frame check.
