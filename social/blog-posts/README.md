# Social posts from the blogs, set 1

Five static posts, three GIFs and two videos from five blog articles.

- `posts.html` holds every frame (`posts.html#s1`). `s` static, `g` GIF, `v` video.
- `python3 prep.py <vectors dir>` makes the navy streets in `art/`; `prep_town.py <vectors dir>` the town in its own colours and `node bus.js <bus/a.svg>` the large bus. Stock artwork, so `art/` and all images stay out of git.
- `node shoot.js <out dir> [scale] [ids...]` takes the pictures.
- `review/index.html` is the review page. It expects the frames as `img/<id>.jpg`.

The GIFs and videos are storyboards until approved. All stops, times, roads and counts are invented examples.
