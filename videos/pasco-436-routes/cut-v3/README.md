# 436 Routes. 220 Drivers. Version 3

46.9 s, 1080 x 1920, voice and music. One thing to look at per shot, words over it. The storyboard is approved before any render (`../storyboard-v3`).

- `script.json` words and shots; `audio/vo_words.json` when each word is said
- `scenes.js` pictures and moves; `overlay.html` type, captions and hand-overs
- `prep.py` cuts the art, in its own colours; `prep.js` cuts the buses out of the vector
- `cut.py` puts every sentence and cut on the beat, mixes, renders: `python3 cut.py <work dir> <out.mp4> [--scale 0.5]`

Not in this public repository (git-ignored): `art/` (Freepik vectors 10600688 and 1531425, and the brand guide's laptop from the
brand-video storyboard r1, frame 07, and the three product screens from BusPlanner's own screenshot
library: stop sets, planned against actual GPS, eligibility chart) and `audio/music*` (Envato, "Product Launch" by blacktrendmusic, licensed by a person).
The voice is ElevenLabs, Jace Thornton Bradford.

Colours and spacing follow the review rules in the repository's `CLAUDE.md`.

Before posting: Pasco County Schools' written OK, a check that the map on the laptop holds no customer data, and a listen by a person.
Say "436 routes became 273" only: 273 is still more than 220 drivers.
