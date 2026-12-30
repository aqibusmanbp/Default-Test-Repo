# BusPlanner videos: rules from review feedback

Read this before designing or changing any frame. Every rule here is a correction already given once. Check every shot against
the list before showing a storyboard. When new feedback arrives, add the rule here in the same commit as the fix.

This repository is public. Keep names, customer details, stock artwork, licensed music and product screens out of it.

## Process

- Storyboard first, stills only. Render nothing, low-res drafts included, until the storyboard is approved.
- In a video, fix a note everywhere the same mistake appears, and say so. For static posts, change only the post that was named.
  If the others may need the same change, say so and ask first. Approved work is not touched.
- Ask before any spend, download, install or upload.
- Blog content: work on one blog at a time. Every static post, GIF and video in a set comes from that one blog, each with its own
  point from it. Do not mix blogs in a set or start the next blog until the person says so.
- Deliver one file for each blog: a zip named after the blog, with all its posts, GIFs, carousels, videos and captions inside.
  Update that same file when content is added. Do not send the pieces as separate files.
- Make one private review page for each blog and keep updating that same page (`social/blog-posts/review/route-knowledge.html` is the first).

## Layout and hierarchy

- One clear order in each frame: one thing is largest, the next is about half its size, the picture comes after. Two items of the same size compete.
- The opening frame is the simplest one: one background, one picture, one question.
- Nothing touches or overlaps the text or numbers: no bus over a number, no caption on the edge of a circle. Leave at least 64 px.
- Leave at least 96 px between the logo and the first line of text. The logo sits at x 108, y 200, 360 px wide.
- The subheading is exactly as wide as its heading, in every design (posts, carousels, GIFs, videos): the longest line of each ends
  at the same point. Break the lines so the others nearly fill that width, and size the heading or the text to match.
- Generous space between the headline and the Book a Demo button.
- Captions sit in the lower part of the frame, like all the text, and end above y 1440.
- With a laptop on screen, place the laptop and its caption a little below the middle, not high in the frame.
- No extra lines, dots or circles that only repeat what the number or the voice already says.

## Colour

- Social posts and carousels have a light background (white or cream). Dark backgrounds did not perform well on BusPlanner's LinkedIn.
- No navy or blue text on a full BusPlanner yellow (#FCBA30) background. Use white, pale blue (#E2ECF4) or navy as the background.
  Small yellow highlights behind a word and the yellow button keep navy text (asked for earlier; follow any newer answer).
- Large display numbers over a picture are light yellow (tints between #FCBA30 and #FEEBC0), not solid navy.
- Nothing too vibrant. Tone stock illustrations down (less saturation, a light veil) so the bus and the words lead.
- A laptop or any object must stand off its background: a clear edge, a darker base, and a soft brand shape behind it on white.
- A street or town behind the bus is in BusPlanner navy midtones (mixes of #00274C and #E2ECF4, neither the darkest nor the palest),
  with the white logo and a navy midtone road. The bus keeps its real yellow and is the one bright thing.
- Real colours for the things a shot is about: yellow buses, real product screens.

## Static social posts

- Follow the layout of BusPlanner's own recent posts, 1080 x 1350: white fading to cream (#FEF4DE), logo about 295 px wide at the top,
  a small yellow label in capitals, a bold Title Case headline in navy, one short supporting line in slate, a scene in the lower part,
  and a navy footer with the topic in yellow on the left and a globe with busplanner.com in white on the right.
- Either centre everything, or align left and put one yellow ring in the top right corner. Mix the two in a set.
- Every headline is two lines at the same size (70 px), in every post of a set.
- The supporting text box is exactly as wide as the headline, with two lines that nearly fill it.
- The key words of every headline are yellow, or navy on a rounded yellow block.
- A scene is a soft illustration with the same amount of detail in every post of a set: painted light and shade, hair in soft
  strokes, a zip, cuffs, leaves, things on the desk. People are drawn adults with natural faces and proportions,
  like the drivers in the route knowledge post. Not a cartoon (big eyes, pink cheeks, round face), and not plain flat shapes
  (both were sent back on the emergency post).
- People look like staff and students in an American school district, the audience of the posts.
- The scene has a person or a hand large in front: drivers, students, a clipboard, a key. Yellow bus, navy
  and royal blue clothes, soft greens, pale houses or a school. Not empty streets, cards or pins.
- Vary the clothes: a light blue work shirt or a soft light green staff jacket as well as navy and royal blue jackets.
- Each post in a set has its own kind of scene. Do not repeat a driver beside a bus.
- One idea to a post and few words. The picture shows the idea and has no text in it.
- Things are used the way people use them: no sticky notes on the back of a clipboard. A dispatcher in the office
  uses a desk telephone, not a radio box. The whole handset shows: earpiece on the ear we can see, hand round the
  handle, mouthpiece by the mouth, cord from the end of the handset. A driver checking the roster holds a tablet, not a clipboard.
- Make new illustrations in Higgsfield (`gpt_image_2_6`, 4:5, 2k), not Freepik.
- A school bus has no second seat beside the driver. Someone riding along sits in the first row, across the aisle.
- A bus must look like a real school bus: a long body with a row of passenger windows and black rails, then the entrance door,
  windshield, mirror, hood and front wheel. It stands on the road. Do not crop it so only the door and front corner show.
- Check generated pictures: the door is on the right-hand side of the bus, hands look natural, no stray letters, no extra parts.
- Rows of buses with "where do the buses wait?" are used in another post. Do not repeat that idea.

## Carousels

BusPlanner's own carousel style, from the approved field trip carousel. It has its own look: the static post rules on headline
size, footer, ring and painted scenes do not apply here. All measures are for 1080 x 1350.

- Order: a cover, then numbered slides with one point each (the sample has five), then a closing slide.
- Everything is aligned left at x 80, with an 80 px margin on the right. Logo at the top left, about 308 px wide, y 75.
- Background: white, with a soft cream glow (about #FEF7E5) from the right-hand side. Numbered slides also have a very faint dot
  pattern at the top left. The scene stands on a flat sand floor (about #F0DDBC) that runs to the bottom edge.
- Font: Montserrat. Headlines bold, Title Case, navy (#00274C). Supporting text regular weight, navy, no more than two lines.
- Cover: small yellow pill with the topic in navy capitals, a headline of about 92 px on two or three lines with the last line on
  a rounded yellow block, two supporting lines, a wide scene, and "SWIPE" with an arrow at the bottom right. No footer line.
- Numbered slides: a big yellow number (01, 02) at y 210 to 305, a two-line headline of about 70 px, then supporting text of
  about 34 px. No pill and no yellow block. Five short progress bars at the top right, one for each numbered slide, with the
  current one yellow and the others pale grey-blue (#C7CFDA).
- Footer on numbered slides: a thin navy line at y 1240, the topic in an outlined pill on the left, busplanner.com on the right.
- Closing slide: the pill, a two-line headline with the last line on a yellow block ("Read the ... Guide"), "Link in the caption"
  with an arrow pointing up after it, a scene with the guide large on the floor (no table), the thin line, LIKE, COMMENT and SHARE with small yellow dots, and busplanner.com on the right.
- Pictures: clean, flat vector scenes with soft shading, no outlines and simple shapes. The scene is in the lower half.
  Main objects in yellow and navy, with a little wood brown or plant green. The background (school, town, trees, hills) is only in
  pale grey-blues (about #9EB4CC to #DCE6F0), so the main object stands out.
- People are simple flat figures shown from head to foot, with small friendly faces, navy, royal blue or yellow clothes and
  a yellow lanyard. This is right for carousels only. Static posts keep their painted people.
- People are large in the scene: a pair is about 490 px tall, a group of four about 380 px. Leave at least 64 px under the text.
- A bus is shown whole, in full side view: a long body with eight windows and both the front and back tyres in sight, with nobody
  and nothing in front of the tyres.
- Keep each scene clean: two main things at most, with empty space round them (a bus and one person, not a bus, a big tablet and
  a line of students). An indoor scene has no coloured wall behind it, only the white background and the sand floor.
- Simple symbols are fine here: tick circles, a bell, a price tag, a dashed yellow line between two things. Screens and papers show
  plain bars, not readable words. Each slide has its own scene that shows its point.

- One-road carousels (`road.html`, a second layout under trial): the footer is on every slide except the cover, the last one included.
  It is the navy footer of the static posts: the topic in yellow on the left, a globe with busplanner.com in white on the right.
  The big years are BusPlanner yellow, bold, not heavy navy. The cover heading is on three lines: The School / Bus Once / Had a Horse.
  "Swipe" (46 px) with an arrow sits at the bottom left of the cover, on the road, in line with the heading. Five short progress
  bars at the top right of slides 2 to 6, none on the cover, the current one yellow and the others #C7CFDA. The cover subheading is large, about 50 px on two lines. The last slide has Like, Comment and Share with icons.
  The sign on the back of a bus reads SCHOOL BUS, never blank. A year sits close to its heading (about 50 px, never 85) and the
  supporting text about 33 px under it. "Today" sits a little higher because of its y. Big letters do not touch each other.
  The 1939 bus stands alone: no people in front of it, and nothing yellow held against a yellow bus.
  Text is the same size on every slide after the cover: year or "Today" 236 px, heading 60 px, supporting text 33 px. Match the
  heading width by choosing where the lines break, not by changing the size.

- Bus-window carousels (`window.html`): light background, white fading to cream. No footer on the cover. "Swipe" with an arrow at its
  bottom right. The navy footer, progress bars, text sizes, line breaks, and SCHOOL BUS sign follow the one-road carousel
  (year 148 px here). On the last slide, Like, Comment and Share sit in the footer, on the left, in place of the topic. Icons there are plain white lines,
  with no yellow circle behind them.

## Pictures and motion

- Professional stock vectors and real product screens, not drawings made here. Static posts may use generated illustrations.
- When the voice talks about the software, show the real screen being used, not a still.
- Captions appear word by word. The opening question is whole on screen from the first frame and the voice says it.
- Visuals fill the whole frame. One brand circle or ring to a scene.

## Sound

- Background music stays at one level from the first frame to the last. It never drops, dips under the voice or fades.
- The voice is calm, confident and crisp, with pauses. Videos stay under 58 seconds.
- No sound effects.
