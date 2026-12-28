# Profile artwork: "A day on the hill"

These scripts generate the animated SVG artwork for the GitHub profile README:
the header, the footer and the six section banners.

## What's here
| File | What it does |
|---|---|
| `build_day.py` | Builds everything: sky and day-to-night cycle, sun and moon paths, clouds, hills, observatory, flowers, fireflies, floating code symbols, name text, footer and section banners. |
| `girl_motion.py` | The girl's left-arm animation (typing, reaching for her drink, sipping, putting it back), computed frame by frame. `build_day.py` imports it. |
| `build_months.py` | Builds the animated header for all 12 months into `assets/months/` for the gallery in the README. |
| `make_thumbs.py` | Optional. Takes the small still pictures for that gallery (needs Playwright and Chrome). |
| `seasons.py` | Everything that changes by month: day length, hill and grass colours, her outfit and drink, the tree, flowers, weather and the monthly sky detail. |
| `fonts/` | Cormorant Garamond and Montserrat, cut down to basic Latin and stored as base64 so they can be built into the SVGs. Both are under the SIL Open Font License; the licence texts are in `fonts/OFL-*.txt`. |

## How to run
You need Python 3 (no extra packages).

```bash
python3 build_day.py assets        # this month
python3 build_day.py assets 4      # preview April
```

This writes `header.svg`, `footer.svg` and `section-*.svg` into the `assets` folder. Copy that folder into your `ramneekkaur` repo, then commit and push.

To see the result, open an SVG in Chrome, Firefox or Safari. The animations play in the browser.

## Seasons
The scene follows the calendar. The GitHub Action in `.github/workflows/seasonal-art.yml` runs every day and commits new artwork only when the month changes.

| Season | Months | Outfit and drink | Look |
|---|---|---|---|
| Winter | Dec–Feb | coat and scarf, hot chocolate | snow, frost-blue hills, bare snowy tree, short days |
| Spring | Mar–May | cardigan, tea | budding then blossoming tree, tulips and daisies, petals, butterflies |
| Summer | Jun–Aug | light top, iced coffee in a glass mug | deep-green tree, sunflowers, dragonflies, most fireflies, long days |
| Autumn | Sep–Nov | cardigan, tea | turning then flame-coloured tree, mushrooms, falling leaves |

Her clothes change colour every month: forest green (Dec), camel (Jan), Valentine's red (Feb), sage (Mar),
butter yellow (Apr), lilac (May), cream (Jun), sky blue (Jul), peach (Aug), dusty rose (Sep), deep teal (Oct)
and wine (Nov). She always holds her mug by the handle and turns it toward her face to sip.

One detail per month: January frost and Orion, February hearts, March first blossoms, April rain and rainbow, May most flowers, June longest day, July Summer Triangle, August Perseid meteors, September harvest moon, October lanterns, November fog, December snow and fairy lights.

The month is written small in the top-right corner of the header (`month_label()` in `build_day.py`).

The fold-out gallery *The hill through the year* at the bottom of the README shows all 12 months. Its pictures live in `assets/months/` and never change, so the daily Action leaves them alone. If you change the artwork, rebuild them with:

```bash
python3 scripts/build_months.py assets/months
python3 scripts/make_thumbs.py assets/months      # optional, needs Playwright
```

To preview any month by hand, run the workflow from the Actions tab and type a month number. The firefly-trail colours in `cosmic-snake.yml` follow the seasons too.

## Things that are easy to change
**In `seasons.py`:**
- `SUNSET`: how long the day lasts each month (fraction of the cycle).
- `MONTH_STYLE`: her outfit colour (and scarf colour in winter) for each month.
- `TREE_COLS`: the tree's colours for each month with leaves or blossom.
- `HILLS`, `DRINKS`: colours for each season.
- `SEASON_OF`: which months belong to which season.

**In `build_day.py`:**
- `DUR = "40s"`: length of one day cycle.
- `KT`: when each part of the day happens (dawn, morning, midday, golden hour, dusk, night), as fractions of the cycle.
- `SKY`, `CLOUD`, `RIM`, `HAZE`, `SUNC`: colours for each part of the day.
- `sun_arc(...)` and `moon_pts`: where the sun and moon rise, how high they go and where they set.
- `observatory()`: `#C9705A` and `#A9563F` are the terracotta dome colours.
- `girl()`: her cardigan (`#D99A9C`), hair (`#141414`), the books and the laptop code lines.
- `glyphs()`: the code and physics symbols that float up from the laptop.
- `BANNERS`: section titles and their sky colours.
- `day_night_text(...)`: the name and tagline text.

**In `girl_motion.py`:**
- `DUR = 20.0`: length of the typing-and-sipping routine.
- `POSES`: the key moments. Each line is
  `(time in seconds, elbow "in"/"out" ("~" = flow through without stopping), hand target (x, y), lean, head tilt, shoulder lift, cup tilt, wrist bend, [upper-arm length, forearm length])`.
- `LAG`: how far her elbow trails her shoulder (seconds).
- `CUP_AT`: where the cup stands on the grass.

## How it works (short version)
- **Painted look:** SVG filters. `feTurbulence` plus `feDisplacementMap` give the wobbly brush edges, a noise layer gives the paper texture, and `feGaussianBlur` gives the glows.
- **Animations:** CSS keyframes handle the repeating effects (twinkling, swaying, drifting, fireflies). SMIL `<animate>`/`<animateTransform>` handle the 40-second day cycle (sky colours, sun, moon, night darkness, lights).
- **The arm:** two-joint inverse kinematics (law of cosines) for each pose, smooth easing and curves between poses, sampled 161 times per loop and written into the SVG as animation values. Her forearm, hand and cup are layered behind her body, so they hide naturally.
- **Self-contained:** GitHub doesn't let README images load anything from the internet, so the fonts are built in and nothing is fetched.
