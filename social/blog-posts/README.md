# Social posts from the blogs, set 1

Five static posts, three GIFs and two videos from five blog articles.

- `posts.html` holds every frame (`posts.html#s1`). `s` static, `g` GIF, `v` video.
- `python3 prep.py <vectors dir>` makes the navy streets in `art/`. The static posts use `art/post_s1.jpg` to `post_s5.jpg`, 4:5 illustrations generated with Freepik's AI image tool (post 1 is mirrored). Keep it out of this public repository: `art/` and all images stay out of git.
- `node shoot.js <out dir> [scale] [ids...]` takes the pictures.
- `review/index.html` is the review page. It expects the frames as `img/<id>.jpg`.

`r2` to `r4` are the Capturing Route Knowledge posts that go with `s1`. They use `art/post_r2.jpg` to `post_r4.jpg`. `e2` to `e4` go with `s2` for Emergency Response and Reunification.

The GIFs and videos are storyboards until approved. All stops, times, roads and counts are invented examples.

`carousel.html` holds the carousels in BusPlanner's carousel style. Make the slides with `PAGE=carousel.html node shoot.js <out> <scale>`.

`road.html` is the one-road carousel (School Bus History): six slides cut from one 6480 x 1350 panorama. Put the generated pictures through `python3 prep_road.py <pictures dir> art`, then `PAGE=road.html node shoot.js <out>`. Slides are `h1` to `h6`, and `pano` is the whole strip.

`window.html` is a second look for the same six slides (`w1` to `w6`): scenes in a bus window on white fading to cream. It uses `art/win_1.png` to `win_6.png`.
`review/school-bus-history.html` is the review page for both. It expects `img/h1.jpg` to `h6.jpg`, `img/w1.jpg` to `w6.jpg` and `img/pano.jpg`.
