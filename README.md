# Company website

Static site, no dependencies. Edit, then run `node build.mjs`.

- `site.config.mjs`: company name, live address, email, LinkedIn, city and clients. Change them here and every page updates.
- `src/pages.mjs`: all words, services, industries and use cases.
- `src/icons.mjs`: the icon family.
- `src/assets/style.css`: design tokens at the top, then components.
- `src/art.mjs`: the logo and its construction drawing, the HomeCanvas logo and the Vizag line drawing.
- `src/assets/logo/`: the logo as transparent SVG files, and all of them in one zip.
- `src/assets/site.js`: menus, the city on the home page, the story and the guide ("How can we help?"). The story and guide words are in `src/pages.mjs`.
- `src/assets/lines.js`: the animated outline drawings (apartment, building, logo) used on product pages and closing blocks.
- `src/assets/demo.js`, `calc.js`: the HomeCanvas live demo and the free tools.
- `docs/`: the built site. GitHub Pages serves this folder.
- `preview/`: the same pages in one file, for private review.

- `src/assets/flow.js`: icon scenes in outlines, on the AI agents card and in the company video.
- `src/dark.mjs`, `src/assets/dark.css`: the dark theme. The build makes it from `style.css` and adds it to the end of the built `style.css`; `dark.css` holds the exceptions. The visitor's browser theme decides which one is used, until they press the button in the header.
- `src/assets/stars.js`: the night sky on the home page.
- `tools/film.mjs`: makes the company video (about 5 minutes). `node tools/film.mjs` draws it again after a change; `node tools/film.mjs stills a1 b2` draws single pictures.
- `tools/film-scenes.js` (the scenes), `tools/film-kit.js` (drawing helpers), `tools/film.html` (the page that draws them), `tools/world.json` (the globe).
- `tools/music.py`: makes the background music (`tools/audio/music.mp3`). It is an original piece calculated by this script, with no recordings or samples from others.
- `tools/story.txt`: the narration, one sentence per line. `tools/voice.py` records it. The voice itself is in `tools/accent.py`, shared with the guided presentation.
- `src/assets/vizag.js`: the 3D city on the home page, Visakhapatnam (three.js). Its map is in `vizag-1.js` (ground, streets, main buildings) and `vizag-2.js` (the other buildings), made by `tools/vizag.py` from Overture Maps and OpenStreetMap data and public elevation tiles. The data licence requires a credit: it is on the About page and linked from the footer of every page. Most building heights are estimated.

## Guided presentation
The text of each page is in `src/tour.mjs`. After a change, run `python tools/tour.py <folder with the Kokoro voice model>` to record the changed clips, then `node build.mjs`.
