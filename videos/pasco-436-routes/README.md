# Pasco County Schools: "436 routes. 220 drivers." (low-res draft)

`pasco-436-routes_draft_540x960.mp4` is a low-res draft of the approved storyboard
(`storyboards/pasco-436-routes/`). Specs:

- 540 × 960 at 30 fps, 47.4 s, 1,422 frames, H.264.
- It has a silent AAC track and no voice yet.
- It follows the storyboard's 14-beat timeline.
- Captions are paged to the planned voiceover. Each word fades in as it would be spoken, by opacity only, so nothing reflows or bounces.
- Lines over scenes and the subtitles also appear word by word. The hook is whole on frame 0, so it can serve as the thumbnail.
- Every shot uses one placement grid, and every graphic stays at least 64 px clear of the text.
- Monitors face the camera.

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
node render.js animatic.html /path/to/frames --workers 3
```

```bash
ffmpeg -framerate 30 -i /path/to/frames/%05d.jpg -f lavfi -i anullsrc=r=48000:cl=stereo -map 0:v -map 1:a -shortest -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 128k pasco-436-routes_draft_540x960.mp4
```

- `build_animatic.py` reads the storyboard's scenes and adds the camera and counter hooks.
  It then appends `timeline.js` (beat times, caption pages, motion) and writes `animatic.html`.
- `layout_check.js` samples every beat at its start, its end and each caption page. It fails
  if a graphic comes within 64 px of text, or if text leaves the safe zone (y 192 to 1440).
- `render.js` draws each frame in Playwright's Chromium and saves it as a JPEG.
  Pass `--width 1080` for a full-size frame check.
