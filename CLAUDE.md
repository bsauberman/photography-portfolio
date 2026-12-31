# Photography Portfolio — CLAUDE.md

Personal photography portfolio for Ben Sauberman, live at **bensauberman.com**.
Static site, no build step, deployed by GitHub Pages from `main`.

- Remote: `git@github.com:bsauberman/photography-portfolio.git`
- Local: `/Users/bensauberman/Desktop/bens_files/photography-portfolio` (moved from `~/src/` in Dec 2026)
- Custom domain via Namecheap; `CNAME` is committed at the repo root.
- Shot on a **Fujifilm X-E4**, with the **Fujinon XF 27mm f/2.8** pancake and now also
  the **Fujinon XC 50-230mm f/4.5-6.7** zoom. The About section in `templates.js` names both.

---

## Working agreements (read first)

These are standing instructions from Ben. They override default behaviour.

1. **Never add a photo to favorites unless he explicitly asks.** Verbatim: *"never add
   somehing to favorites unless i explicitly ask for it."* Favoriting also decides what
   can appear as a hero, so it is never a safe "while I'm here" addition. The same goes for
   `"homepage": true`, which puts a photo in the hero rotation without favoriting it.
2. **Don't suggest pushing.** He batches commits and says "push" himself. Commit freely;
   wait to be told before `git push`.
   **Exception, cloud sessions:** push the session's own branch after every update, without asking. His Mac runs
   `live.sh`, which pulls that branch every 10 seconds, so he only refreshes localhost. Never push to or merge into
   `main` (that publishes the site) until he says so. In a cloud session give him `live.sh` in place of `serve.sh`.
3. **Test instructions are exactly two lines: the command, then the URL.** No checklists,
   no "verify that…", no validation scripts for him to run. Run those yourself and report
   the result in one line. Verbatim: *"for how to test i just wanted the command to start
   the script then the url to paste to see. not all this other crap."*
   Use the **absolute path** — he pastes it into whatever terminal is open:
   ```
   /Users/bensauberman/Desktop/bens_files/photography-portfolio/serve.sh
   ```
   http://localhost:8000
4. **Lead with TLDR bullets, then a tightened body.** Roughly 30% more concise than default.
5. **Prose he'll paste elsewhere gets plain text**, no markdown formatting.

---

## Design direction

### Aesthetic: editorial minimalism
Should feel like a high-end photography magazine — clean, elegant, confident. The photos
are the star; everything else recedes. Gallery exhibitions and print editorials, not
template websites.

### Principles
- **Photos are freeform, not grid-locked.** Varied sizes, mixed aspect ratios, asymmetric
  placement. Curated by hand, not auto-generated.
- **Generous negative space.** Whitespace is a design element.
- **Typography minimal but refined.** Display serif for headings, clean sans for body. Two
  fonts, thin weights, wide tracking on small labels.
- **Monochrome UI, colour only in photos.** Site chrome is black, white, grey.
- **Full-bleed hero**, name overlaid, scroll to enter.
- **Subtle motion.** Gentle fades. No parallax, no aggressive animation.

### Avoid
- Rigid grids with uniform card sizes
- Drop shadows, gradients, rounded cards
- Generic template aesthetics (Bootstrap/Squarespace)
- Fonts: Inter, Roboto, Arial, system-ui
- Purple/blue-purple schemes

### Two deliberate, approved exceptions
Both were discussed with Ben and chosen knowingly. Don't "fix" them back:
- **The collections panel is a uniform grid of cover tiles.** The no-rigid-grids rule
  protects the *gallery*, where the photos are the work. An index is chrome, and
  uniformity there is what makes 50 collections scannable.
- **That panel has a drop shadow.** Ben asked for separation directly. An overlay is the
  one place a shadow does real work rather than decoration.

---

## Architecture

Config-driven, no framework, no bundler, no npm dependencies.

```
site-config.js   → window.SITE_CONFIG   (collections, filters, contact)
templates.js     → builds all shared markup, replaces <div id="app">
script.js        → ES module; all behaviour. Fetches photos.json.
photos.json      → every photo + metadata
style.css        → single stylesheet, CSS custom properties for theming
firebase-config.js → Firestore keys for likes + guestbook notes
```

**Load order matters** and is identical in all 53 route files:
```html
<script src="site-config.js"></script>   <!-- classic: defines window.SITE_CONFIG -->
<script src="templates.js"></script>     <!-- classic: runs immediately, replaces #app -->
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script src="firebase-config.js"></script>
<script type="module" src="script.js"></script>  <!-- deferred by nature -->
```
`templates.js` ends with an IIFE that finds `#app` and calls `renderInto`, so the DOM
exists before the module runs.

### Routes
52 directories, each a 26-line shell whose only job is its own `<head>`:
50 collections + `/all` + `/favorites`. Plus `index.html` at the root.

Every route file is identical except `<title>`, the `<meta>`/OG block, and — for
subdirectories — `<base href="../" />`, which makes all relative paths resolve from the
repo root. `shuffled` is a filter but has **no route directory**.

**A collection's route directory name must equal its `id` in site-config.js.**
`getCollectionFromPath()` reads the path to pick the initial filter.

Because `work()` is part of `renderInto`, **the hero, nav, gallery, map, about, notes and
footer are on every route** — a collection page is the same page with a filter pre-applied.

### Trackers — `/trackers/`, `/trackers/2026/`, `/trackers/2026/{climbing,skiing,running,hiking,biking,lifting,concerts,games,movies,music,books,cube,flights}/`
A second section, linked from both nav copies in `templates.js`. Eighteen standalone pages: they do
**not** load `site-config.js`, `templates.js`, `script.js` or `style.css`. They share
`trackers/assets/tracker.css` (tokens + the slim top bar) and `theme.js`, which reads and writes
the same `localStorage.theme` as the rest of the site, plus one stylesheet each. Climbing loads
Chart.js from cdnjs.

**Every file under `trackers/` is generated. Don't edit it by hand.** Run
`python3 trackers-drafts/_src/publish.py && python3 _tools/sports.py`. The first deletes and rewrites the folder;
the second adds the Skiing, Running, Hiking, Biking, Lifting, Games, Books, Cube and Flights pages and the Activities / Entertainment grouping, so **never run the first alone**. The one exception is
the link previews, all 1200x800: `images/og-trackers-*.jpg` (thirteen), which are screenshots of the pages, and `images/og-calendar-<year>.jpg` (four), which show only that year's calendar (Ben asked, for the main page) and are made by `_tools/og_calendar.js`. `/trackers/` and `/trackers/2026/` share one.

**`trackers-drafts/` must never be committed.** It's ignored through `.git/info/exclude`, exists
only on this Mac, and holds the originals with friends' names, climb notes, gym cost and the raw
Strava log. `publish.py` removes all of that from the data itself, not only the display, then
prints any friend's name still present. The remaining hits should all be artists, directors,
films or places; read them before committing. Ben hasn't ruled on whether names may show, so
the default is that they don't.

- **Two categories, Activities and Entertainment** (Ben's structure; Entertainment was called Content until Dec 26 2026, and its link is still `#content`): Activities is Climbing, Skiing, Running, Hiking, Biking and Lifting; Entertainment is Concerts, Movies, Music, Books, Games, Cube and Flights (last, Ben asked, since its map takes up room) (Ben confirmed Flights belongs here). The bar, both year pages and
  the nine newer pages come from `_tools/sports.py` (committed, safe to run twice, holds no private data).
- Skiing data: `_tools/ski_2026.json`, one entry per 2026 ski day from Strava (altitude, runs, top speed; no names or notes). Runs, vertical
  and top speed are all from Slopes; `strava_added` in it is now the Slopes total of Dec 12, 13, 17 and 22 (Ben sent the files Dec 26 2026).
  New ski days need adding to the JSON by hand; the script stops if its days don't match the Activities page.
- Running data: `_tools/running_2026.json`, one entry per 2026 run from Strava. Names are cleaned by hand: no friends, times of day, home
  towns or injuries; New Jersey stays at state level. "Trail" in the Strava name or type means a trail run, same rule as Activities, and the
  script stops if trail or road totals differ from that page. Seven short or indoor runs plus the South Beach one have no elevation.
- Hiking data: `_tools/hiking_2026.json`, one entry per 2026 hike from Strava, cleaned by hand like running. `trip` ties a day to an overnight
  trip in the Activities data and `photos` is the collection id it links to. The script stops if days, miles, feet or nights differ from
  the Activities page. Only Strava type Hike counts, so Jurassic Park (a Walk) isn't there.
  Chihuahua Lake (Sep 12, a day hike) was only on his Apple Watch: it has `"source": "Apple Watch"` and no profile, and `sports.py` adds it
  to every Activities total. If it reaches Strava and `publish.py` picks it up, the script won't add it twice, but replace the JSON entry with Strava's numbers.
- Biking data: `_tools/biking_2026.json`, one entry per 2026 ride from Strava, cleaned by hand like running, plus `past` with 2023-2025 road and
  gravel totals. Ben asked for three categories: road, gravel, mountain. Mountain is Strava's type or "MTB"/"mountain bike" in the name; gravel is
  Strava's type or "gravel" in the name; the rest is road, except Route 41 from El Chaltén,
  set to gravel by hand because the road is mostly unpaved. After changing a `kind`, rerun `publish.py` first so the Activities rows are split again. **E-bike rides aren't counted anywhere in the trackers** (Ben, Dec 26 2026): not in days, hours, feet, activities or the calendar. `_tools/ebike.json` has how many there were each day, and `sports.py` takes them out of `publish.py`'s data; it stops if a new one isn't in that file. `sports.py` also splits
  "Road and gravel" into two rows on the Activities page, and stops if the parts don't add up to the old totals.
- **Maps** on Skiing, Running, Hiking and Biking (Ben asked for them in place of elevation profiles): `_tools/map.js` draws the route over a grey image from
  `images/trackers/maps/` (498 files, 22MB, `<sport>-<date>-<n>.webp`). `python3 _tools/maps.py` makes the images and `_tools/maps_*.json` from
  `_tools/tracks_*.json`, and only draws what's missing. It needs numpy, pillow, polyline, pyarrow and shapely. Then run `sports.py`. Dark mode is an SVG filter on the same image.
  **The tracks have Ben's home cut out: road runs and rides stop short of a hidden circle, and New Jersey outings have no map.
  The repo is public, so never commit a raw Strava track or where that circle is.** A new outing without a track just says "No route recorded".
  `room()` in `log.js` reserves room for the longest name so nothing moves while dragging the slider; test changes by dragging with a mouse, not only by setting the value.
  The © OpenStreetMap line on each map is a license condition; keep it.
- The "Where I skied / ran / climbed" pin maps were **removed** on Dec 25 2026 (Ben: low-res and not informative). Don't bring them back; `git show 3917f52:_tools/places.js` and `places.json` have them.
- **The map of each day sits beside its details on a wide screen** (`_tools/log.css`), so it isn't all you see when the page opens (Ben). He likes the map itself; keep it. Phones have it full width.
- The Skiing page's first number is **Days** (Ben: how many days he's skied should be easy to find), with the runs under it.
- The Northern Indian Peaks loop (July 27 to 29 2025) is one recording on Strava, but it was three days, so `past.json` has three entries. The miles are Ben's own; feet and hours come from the breaks in the recording. If `past.json` is ever rebuilt from Strava, split it again.
- **Days is the first number on every sport page** (Ben, Dec 26 2026): `daytot()` in `sports.py`; Climbing counts inside and out. Hiking's All shows every backpacking trip, newest first under its year (Ben).
  Sep 24 2024 (Rifle, day 2) was never recorded; Ben confirmed he climbed, so `sports.py` adds it to `activities.js`: 131 climbing days in 2024.
- The Hiking page ends with **Longest hikes** (ten by miles, one row per day) and **Highest points**, half the width each (Ben, Dec 26 2026).
- Titles are Climb log, Ski log, Bike log, Run log, Hike log (Ben: "not ing").
- **One color per ski resort** (Ben's request; region groups felt arbitrary): `RESORTS` in `sports.py`, light and dark, on the skiing map, chart, key and Mountains list. A new resort needs a new pair.
- The sport graphs are **52 weekly columns, stacked, one block per outing** (`weekly()` in `sports.py`). Ben didn't like the thin daily bars they
  replaced.
- **The Lifting page has no slider** (Ben: it added nothing); pointing at a session gives its date, length and the day's other sports.
- Lifting data has no file of its own: `sports.py` reads days, minutes and the day's other sports from the Activities `data.js`, so it updates with
  `publish.py`. Earlier years come from `early.json`. Strava and Apple Health hold no exercises or weights. Ben doesn't want a page for Other.
- **All plus a button per year** (Ben asked to go as far back as the data can be trusted), opening on 2026: Skiing 2023, Running 2017 to 2019 and 2023, Hiking 2022, Biking 2019 to 2022 and 2024,
  Lifting July 2021, Flights and Concerts 2017, Climbing 2023. All has one chart row per year. `use()`, `views()` and `chart()` in `sports.py` write every view into the page,
  `_tools/log.js` switches and runs the slider, and hides the map in a year with no routes. `_tools/concerts.js` replaces the copy `publish.py` makes. Music has 2015 on, Movies 2022 on (Ben's files, Dec 25 2026). Books stays at 2026: he's just starting to read again and there is no older list, so don't ask.
- **Movies** is built whole by `sports.py` like Games (Ben, Dec 26 2026: the page `publish.py` wrote came from a dashboard, was in first person, too wordy and too big). Totals, a strip of posters, by month, ratings, five stars, more and less than Letterboxd, where, who, decades. No sentences. Pointing at a 2026 film also says where he watched it, never who with (Ben); so does the strip on the year page. 2026's films are `_tools/movies_2026.json`. The old page is in git before that date.
- **A gold star marks Ben's favorites** (he asked): concerts he picked, films he gave five. On the Concerts and Movies pages and their rows on the year page. `STAR` in `sports.py`.
- **Backpacking** (once Nights out) on the Hiking page (Ben: too much white space, slow to read): three photos per 2026 trip (`NIGHTS`, 440px tall in `images/trackers/nights/`), the trail's profile with every day labeled, a tent or a hut at each night. Each trip has its own scale. Chihuahua Lake's high point is the lake's own, 12,175 ft, typed into `hiking_2026.json`.
- Each stadium has its state after it, or the country abroad (Ben). Tickets spell out both teams' names next to their scores, no codes like COL (Ben, Dec 26 2026). Every ticket on Games has a small ball and the league, MLB or MLS, and "College football" for college (Ben).
- **Music before 2026** (and All) is drawn by `_tools/music.js`; 2026 stays as `publish.py` writes it, wrapped in `#y2026`. Totals: `_tools/music_years.json`, made by `python3 _tools/music_data.py lastfm.csv names.json`
  (never commit the CSV; it's a play log), and `_tools/movies_past.json`, 89 films from the Letterboxd export plus runtime, director and average from each film's page. No reviews or tags. Their images are in `images/trackers/artists/` and `posters/`, since
  `publish.py` rewrites `trackers/`. Artists with no photo that is surely theirs get a grey square (`NOPIC`).
- **A ski day from a `.slopes` file** (a zip: `Metadata.xml`, `GPS.csv`): add it to `slopes.json` and `ski_2026.json` with `miles` (downhill only) and `moving` (Strava's moving seconds), its route to `tracks_2026.json`, run `maps.py`, then `sports.py`, which adds it to every total
  if `publish.py`'s data ends before it. Vail, Dec 25 2026 came in this way. Don't commit the file itself. Lifts after `publish.py`'s data ends go in `lifts_after` in the same file (date, seconds).
- Climbing 2023 and 2024 have days, crags and gym minutes but **no pitches** (checked against Ben's own list, Dec 25 2026: it's all he has), so `sports.py` adds the two buttons and hides every pitch section for them.
- `_tools/early.json` is from before Strava, out of Ben's Apple Health export: Garmin runs (duplicates and split runs merged), 2022 Apple Watch hikes (named by hand from their routes), every lift's minutes
  July 2021 to 2025, and late-2022 ski days (season lines only). Dates, distance, minutes and climb only: **never add heart rate, calories, weight or times of day.** Left out: two short Acadia hikes in 2021 and one 1-mile run in 2021. `ride` is 2019 to June 2022 from
  Garmin and Apple Watch, all road, plus Strava's one regular ride of 2022 (Sep 5). Ben said to count them as regular bike and not to sort out e-bikes. Every other Strava ride from July 2022 through 2023 is marked e-bike, so 2023 has no button. Checked by speed (Ben's idea): his e-bike rides
  average 16 to 22 mph (one slow night ride at 12.8), his regular road and gravel rides 8 to 15, and all 44 older rides 5.5 to 15.3. Lifts over 3 hours have no length, since the watch was left running.
- `_tools/slopes.json` is the real Slopes export (Mar 5 2023 to Dec 25 2026): runs, vertical and top speed per day and mountain. It overrides Strava estimates on the Skiing page.
  Jan 7 to Mar 4 2023 has 11 days with no mountain or vertical. A lone off-piste run on May 15 2024 isn't counted, same as Activities.
- `_tools/past.json` is 2023 to 2025 from Strava (ski, run, hike, ride), with `tracks_past.json` and `maps_past.json` beside the 2026 files. Names cleaned like 2026; plain "Afternoon Run" titles became "Boulder run".
  `sports.py` stops if any year differs from the Activities page. Elevations are from terrain data. Ski days that never reached Strava show without a map.
  Ben lived elsewhere before 2025: that address and a repeated start in Delaware have their own hidden circles in the tracks.
- **Keep the sport and Flights pages short** (Ben found them too busy, Dec 2026). Each has its totals, the map, the weekly chart, and one or two things only that
  page has. Records, year-by-year tables, distance-and-climbing dots, monthly bars, weekdays, airlines and airports were cut on purpose; don't bring them back. Notes are one short line.
- `sports.py` ends by adding `?v=<hash>` to every tracker stylesheet and script. Without it a browser pairs a new page with an old cached file, which broke the maps on Ben's
  Mac on Dec 24 2026. `live.sh` also sends `Cache-Control: no-cache`; `serve.sh` doesn't.
- The sport pages, Books and Flights share `_tools/log.css`; all with a slider share `_tools/log.js`, and the four with maps share `_tools/sport.js`; edit files in `_tools/`, not the copies in `trackers/assets/`.
- Look: Ben picked "matches the site" (look C) for the first four. A and B live on in the drafts.
- Books data: `_tools/books_2026.json`, typed from what Ben pasted from Goodreads: title, author, cover, stars, date finished (month only if that's all there is).
  **No reviews**: Ben said just the rating. Covers are 480x725 WebP in `images/trackers/books/`, from
  `books.google.com/books/content?id=<volume id>&printsec=frontcover&img=1&zoom=1&fife=w800`; look at each one, since some editions return a blank or a different book.
- Flights data: `_tools/flights.json`, every flight since June 2017 from the "My flights" dashboard Claude built out of his Gmail in Dec 2026. That source also has confirmation
  codes, fares, seats, notes and future flights. **None of those may be committed.** Add a trip only after Ben is home, then move `through`. The Dec 23 2026 to Jan 1 2027 Hawaii trip was canceled, and its six flights were removed from that dashboard too. Dates before 2026 are month only.
  Six flights that dashboard missed came from Gmail on Dec 25 2026: Miami (Dec 2021), Mexico City (May 2024) and Paris Orly (Oct 2024), both ways. A search of foreign airlines from 2019 to Aug 2025 found no others,
  and every US airline email since 2020 matches the data. The legs that never reached his Gmail are around his San Jose work trips. July 2025 San Jose to Los Angeles to Denver was added on Ben's word (no airline, so it's `""` and left off the page).
  The two May 2026 legs (Denver to San Francisco on the 8th, Orange County to Denver on the 17th) came from Ben's work email, Dec 26 2026. Still open: New York to San Francisco (June 24 2024). Booked but not flown: Delta Nov 2022, Frontier to Orange County May 2025.
  The page opens on 2026 like the others (Ben asked). Views with earlier years chart by month, since those dates are month only.
  `land` is the Natural Earth coastline, already projected; `sky()` in `sports.py` puts airports and routes in the same projection.
- **No Bird log for now** (built and taken out Dec 26 2026): Ben didn't like it there yet, and may add it next year from Merlin once the list is fuller. Don't bring it back until he asks. The whole page is in git at `f264cfc`; the nine birds from his photos stay in `_tools/birds.json`, and `_tools/birds.py` cuts their pictures.
  When it returns: wild birds only, and **only ones he says he saw or that are in his photos, never likely ones**.
- Music comes from `_src/lastfm.csv` (his Last.fm export, December 2015 on) through `_src/music.py`, which
  `publish.py` imports. Only totals ship: no username, no play log. To refresh it, replace the CSV. Any artist
  the page newly needs must have a photo in `_src/artists/` or the build stops.
- Artist photos are from Spotify (Ben asked for Last.fm or Spotify). Last.fm blocks automated visits with a bot
  check, so leave it alone. Route used: the CSV's MusicBrainz ID -> MusicBrainz API -> Spotify artist link ->
  `open.spotify.com/oembed`. Match by ID or by a song, never by name alone: MusicBrainz's first "Augustine" is a jazz pianist.
- Climbing is plum, `--climb` in `sports.py`: Ben found the old teal (`--pin5`) too close to skiing, which he wants kept blue.
- **Calendars** (year page and Activities): hovering a day lists what happened ("5.3 mile trail run from Bluestem to Mesa"), a day with several sports shows a diagonal stripe of each color, longest first, and the
  key says how many days each sport had ("Climbing (120 of 365)"). All Ben's requests. The sentences are built at the end of `sports.py`; `WHERE` holds the names its rules would word badly, so read the wording of a new outing.
  Minutes of the other sports are in `_tools/others.json`. The heading is "Calendar"; he found "Every day out" AI-sounding.
- **Every graph says more when pointed at. General rule from Ben**, so a new graph needs it too. `_tools/hover.js` is on every tracker page: put `data-h="first line|second line"` on the piece (or `title`, which it takes over).
  The pages with a slider read it from `DAYS`, and most of the rest is filled in near the end of `sports.py`. Only Climbing's Chart.js charts have their own labels.
- **On the year page the calendar is the main graph and the sports are small pieces of it** (Ben: "graph overload", equal importance felt wrong). `subs()` in `sports.py` draws one per sport: the calendar's color, days of 365,
  hours each week with a labeled axis. Each has its own scale (Ben asked: on a shared one biking and lifting were too small to read). They double as the calendar's key, and pointing at one shows only its days. Don't bring back the full-width sport rows. The weekly pitches-by-grade chart moved to the Climbing page ("Pitches by week"), in his spreadsheet's order.
- **A click leads to that very thing** (Ben, Dec 26 2026): every piece of every graph on the year page opens its item on its own page, by an address like `running/#2026-07-27`, `flights/#2026-10-22-DEN-EWR`, `concerts/#n79`. `_tools/go.js` does the clicking and the pointing out, `log.js` and `climbing.js` open a day. A new graph needs `data-go` on its pieces. Every day on the calendar opens a small menu of its sports, even with only one, and pointing at a day shows the same thing (Ben). Other sports have no page, so they're dimmed there.
- **A graph on the year page is also on its own page** (Ben): hours each week on the sport pages (Lifting's own graph already is that), the concert photos, the albums each month (2023 on, in place of Album of the month; older years keep that), and the hops with the plane, which are the 2026 view of Flights. The older map there shows only for other years and All.
- Titles are all "<thing> log": Music log, Movie log, Concert log (Ben). The Music page's words aren't in first person (Ben).
- **Concerts**: Night by night is small cards, the artist's photo and the venue's drawing (Ben: it dragged on, and he wants the artists there). Every act needs a photo or `sports.py` stops. Every show since 2017 is on for every year, blue circles for concerts, rust squares for festival days.
- **Backpacking** is the word, not nights out or overnight trip (Ben).
- **Order of Activities on the year page** (Ben): the calendar, the sports directly under it, then Hours last. 2026 is drawn in two rows, January to June over July to December (`halves()`), so its squares stay big, with 2025, 2024 and 2023 in a column on the right (under it on a phone), also in two rows each (Ben: in one row the squares were too small to read). The column's width is set so both sides end about level.
  Each year's line reads "294 days / 425 activities" (Ben, Dec 26 2026). The calendar is titled "2026 calendar" and has a color key right under the title, since the sports below weren't an obvious enough key; pointing at a name in it (or at a sport's graph) shows only that sport's days, and the day count of all four years changes to that sport's (Ben). Hours (`hours_chart()`) is small, the size of one sport's graph (Ben: "more of a side graph"), with no lines for earlier years; he had them taken out. Don't add the Activities page's hours by sport bars next to it: Ben asked, then saw both were hours and took it back.
- **Music row on the year page** is album covers (Ben: covers instead of artists): each month's ten most played albums, ranked left to right from the top, repeats and all ("I want the data to be true"). The column's height is all the plays that month, and each cover's area is its share of the ten (Ben asked), in rows cut so the covers stay near square. `music_row()`; `row` in `_tools/music_albums.json`. The artist versions are in git at `c63510b`. It has a plays axis, and its caption stays short (both Ben).
- The year page's title is "Ben's 2026", and the line under it is "What I did this year, and how much." (his pick)
- **Flights row on the year page** is one line hopping from airport to airport: a hop per flight, height by miles, airport codes at each stop, a color per place, a break where the next flight leaves from somewhere else. `hops()` in `sports.py` draws it three times, in one, two and four rows, for each screen width. Trips and colors are in `_tools/trips_2026.json`.
  Before it were airplane windows with his photos, first per trip, then per flight; Ben decided against photos here (Dec 26 2026). He wants the number of flights and each one's codes to show. The Dec 18 to 21 2026 New Jersey trip was canceled, so its two flights are out.
- **Plane over the world map** (Ben's idea, Dec 26 2026), under the hops: `fly()` in `sports.py` writes the map, `_tools/fly.js` flies the year's flights in order, about 45 seconds, then starts over. It runs only while on screen, has a Pause button, shows the finished map when motion is turned off, and lights up the matching hop above.
  It's drawn at 42% of its height, and the hops are 70px at most (Ben wanted both shorter, twice). It has a slider to go through the flights by hand (Ben asked for both), and sits right under the hops.
  A dotted line joins two flights with a gap between them. Ben had the caption about breaks in the line taken out.
- **Games** (`_tools/games.json`): every pro and college game he's been to, typed from 30 Momento screenshots on Dec 26 2026. Never the name of who he went with. Stadiums go by today's name, and New Jersey ones say only the state. Momento had June 24 2007 backwards: the Mets were at home and won 10 to 2.
- **Venue drawings** (Ben's idea) sit under each 2026 concert on the year page and the Concerts page: `_tools/venues.json`, one 80x60 SVG per venue, each in its own color. Ben found the first straight-edged black ones too rigid and asked for playful: keep the walls bent, the corners soft and the sign letters bouncing. All 44 venues have one, and a new one without stops `sports.py`. Drawn from written descriptions: East End Studios, Mission Ballroom and
  Kentucky Exposition Center (drawn as the festival's two stages) are the least certain. The other least certain ones are Visulite, The Ritz, Music Box, Belly Up, Larimer Lounge, Recess, Prospect Park, Xfinity Center and Wells Fargo Center.
- **Elevation gain** is beside Hours on the year page (Ben asked for the old graph back), with one key for both. Feet for hikes, runs and rides come from their pages; `_tools/feet_2026.json` has outdoor climbing by day. It stops if the total is off from the Activities page.
- **Albums on the Music page** (Ben thinks in albums as well as artists, and gave a free hand; he'll say which sections stay): Albums I played most, Album of the month (of the year on All) for the years before 2023. Song after song, What a concert does and New to me were taken out (Ben, Dec 26 2026); don't bring them back. Totals are `_tools/music_albums.json`, made by `music_data.py`,
  where the rules are written down: editions counted together (`SAME` lists the ones with a different name, like Portal and Portal (The Otherside)), singles left out. Covers are 400px in `images/trackers/albums/`, from Spotify: MusicBrainz artist ID -> Spotify artist page -> album -> oembed, matched on the album title. A missing cover stops `sports.py`, except the `NOCOVER` ones that aren't on Spotify, which get a grey square.
- When each one took over has each artist's total plays under the name, not the biggest week (Ben, Dec 26 2026).
- On the Music page the first two sections are small on purpose (Ben: "it's just all too big"): 11 artists in two rows with the first one double size, 8 albums in one row. The artists should fit on a laptop screen without scrolling.
- **Movies watched after `publish.py`'s data** go in `_tools/movies_after.json`, poster in `images/trackers/posters/`; `sports.py` adds them to every count. `w` can stay empty until Ben says where; fill it in later and it updates.
- Lifting's graph has two colors, only lifting or another sport too; Ben didn't want climbing separate.
- `sports.py` adds the calendar to the year page and removes the all-sports hours graph `publish.py` writes there (Ben's request)
- Year-page graphs are colored (Ben's request) with each tracker page's own colors from `--pin1..8`: activities by
  sport, flights by destination. On the Climbing page, "Pitches by week" is by grade (Ben asked, in place of onsight, redpoint or fall).
- Hours count **all sports** (Ben's call: feet felt arbitrary and left out skiing).
  Climbing hours come from Apple Health, then Strava after that export ends; they are whole sessions, while runs,
  hikes and rides are moving time.  June 9 2025 (climbing)
  has no recorded time anywhere; `publish.py` stops if any other day lacks one. The hours are worked out in `_src/bake.js`.
- **There is no Activities page any more** (Ben, Dec 26 2026: the main page covers it). `publish.py` still writes one; `sports.py` keeps its data as `_tools/activities.js`, which every other page is checked against, and deletes the rest. Notes that say "the Activities page" mean that file.
  "Activities" in the bar goes to that heading on the main page. The old page is in git at `trackers/2026/activities/` before that date. Hours by sport exist only for 2026
- **`/trackers/` is the latest year's page itself**, not an index of years (Ben asked for that). It has
  the same content as `/trackers/2026/`. `publish.py` has 2026 written into it.
- **2023, 2024 and 2025 have the same page** (Ben, Dec 26 2026: 2026 stays the default, with every section kept): `trackers/2023/` to `trackers/2025/`, built by `yearpage()` at the end of `sports.py`, with links beside the title. The chosen year is the big calendar and the other three sit beside it.
  They stop at 2023 because the sports before it are patchy. No Books row, no Biking graph in 2023 (all e-bike), and no climbing feet in 2023 and 2024 (never recorded; the line says "without climbing"). Everything links to that year on the item's own page: `concerts/#2024`, a film as `#bottoms@2024`, an album as `#2024.jun.<album>`.
  Hours are worked out the way 2026's are, except for what is in `_tools/minutes_past.json` (made once, by hand): climbing outside is that day's total from Apple Health less its other sports, and 25 ski days that never reached Strava are their recorded length times 0.65, the usual share of moving time. Sep 24 2024 and June 9 2025 (climbing) have no time.
  Trips and colors are in `_tools/trips_past.json`, by each trip's first flight, since those dates are months. The albums are `rows` in `music_albums.json`, and are on the Music page too for those years, in place of Album of the month.
  May 15 2024 was one short backcountry run: Other on the calendar, not a ski day.
- **The year page's Concerts row is artist photos in order, grouped by month** (Ben: dots on a timeline looked silly with so few shows). `gigs()` in `sports.py`. Photos come from the Music page, or from `images/trackers/artists/` for artists that page doesn't have,
  named like `chris-stapleton.webp`; a 2026 show with no photo stops the script. In a cloud session, `i.scdn.co/image/<id>` serves the image the oembed link names. No row under Entertainment lines up with the months, so there are no shared month labels.
- The year page's poster strip copies the one that opens the Movies page: even slices in watch order,
  one poster open (The Odyssey first), slide across to open another. Ben rejected two date-placed versions, one
  with gaps and one with uneven widths. It doesn't line up with the month labels, so the caption says
  "in the order I watched them". Code: `trackers/assets/year.js`.
- **Concerts after `publish.py`'s list** go in `_tools/concerts_after.json` (three so far, through Nov 14 2026); `sports.py` adds them everywhere. Never who he went with.
- **"Trackers data" in Ben's Google Drive is where he puts new things** (Dec 27 2026): one folder per page, a Google Sheet of everything so far in most of them, and any files he uploads (Slopes, screenshots, Last.fm exports, itineraries). When he says **"fetch the new stuff"**: find the folder by name with the Drive connector, look in every subfolder,
  compare each sheet's rows with `_tools/` and look for files not used yet, then also check Strava, his Letterboxd feed and Gmail. Add what's new to `_tools/`, rebuild, check, push the branch, and tell him what was added. All the privacy rules above still apply to what he uploads.
  The connector can't add rows to a sheet that exists, so what comes from Strava isn't in the sheets; `python3 _tools/export.py` writes fresh ones to `_trackers-data/` if he wants a new copy. Never delete or replace his sheets.
  **It's private: `_trackers-data/` is ignored by git. Never commit it, or any file of his, or a link to the Drive folder.** The branch `main-26008u` has the spreadsheets in its history (commit 761c5a9), so publish from it as one new commit on top of main (`git commit-tree HEAD^{tree} -p origin/main`), never by pushing or merging the branch itself.
- **New outings from Strava, after `publish.py`'s data ends:** a gym climb goes in `_tools/climb_after.json` (date, seconds), a lift in `lifts_after` in `ski_2026.json`, and a run in `running_2026.json` with its route in `tracks_2026.json` (cut near home first), then `maps.py` and `sports.py`. Climbs, lifts and runs work on a day with other sports; a Slopes ski day must have the day to itself, and hikes, rides and outdoor pitches don't work yet, so `sports.py` stops.
- **`trackers-drafts/` is also in that Drive folder**, in "Site builder (trackers-drafts)", as four zips to unpack into one folder (Dec 27 2026). `lastfm.csv` isn't in them: join the zips in Music. So a cloud session can run `publish.py` too, which **new music for 2026 needs**.
  Do it in a copy in the scratch folder (`git archive` plus a link to `images/`), never in the repo, where nothing there ignores `trackers-drafts/`. It calls the Mac's `jsc`, so put `_tools/jsc.js` (needs Node) at that path first. Then run `sports.py` and copy `trackers/` and `_tools/` back. Checked: this gives exactly the site that's live.
- **Cube** (Ben, Dec 28 2026: he learned the Rubik's Cube and expects to keep at it): he says his times and any change to his method in chat, and they go in `_tools/cube.json`. `days` is each day's times in order; he wants the day's best to stand out and the others there too. `changes` is what he calls innovations: date, `after` (how many of that day's solves came before it), a short name, what changed.
  They're numbered lines on the graph ("Getting faster") and a list under it. When the method changes, edit `steps` and `algs` too, and `CUBES` in `sports.py` (the drawings of the cube after each step). His algorithms were run through a simulated cube and are right; do the same with a new one before it goes on the page.
  On the year page (Ben, Dec 31 2026: "i should see the cube at least somewhere") each day's best is a small solved cube, the other solves are loose stickers, and a big cube beside the graph goes through his eight steps once whenever it scrolls into view (`cuberow()`, `go.js`).
  All years share one graph, one column per day, tested with six weeks of made-up times. Remake `og-trackers-cube.jpg` once there's more to see.
- **A day with no activities**: move `THROUGH` in `sports.py` to that date, so the calendar says "Rest day" and not "Not added yet". Move it with every update, too: it's the last day that has been checked (Dec 30 2026).
- New films can be read from his public Letterboxd feed, `letterboxd.com/bsauberman/rss/` (title, year, date, stars; checked Dec 27 2026). It says nothing about where he watched them.
- Known gaps: Climbing's gym days after
  Oct 14 2026 come from the Activities data, so both say 89.

---

## Data model

### `photos.json` — 399 entries, 65 favorites, 77 with `fileXl`

Canonical key order (keep it; edits are done by string manipulation):
```
id, file, fileFull, fileXl, collection, title, location, date,
camera, filmSimulation, size, favorite, homepage
```

```json
{
  "id": "wl-spires",
  "file": "images/willow-lakes/DSCF3608-thumb.webp",
  "fileFull": "images/willow-lakes/DSCF3608-full.webp",
  "collection": "willow-lakes",
  "title": "Spires Above the Upper Lake",
  "location": "Willow Lakes - Eagles Nest Wilderness, CO",
  "date": "Sep 19 2026",
  "camera": "f/6.4, 1/1250s, ISO 640",
  "filmSimulation": "Classic Negative",
  "size": "tall",
  "favorite": true
}
```

| field | notes |
|---|---|
| `id` | Unique. Convention is a short collection prefix + subject (`wl-spires`, `ch-lake`). Prefixes in use: `ap ba bl bo bp bs bv cb ch cl cr cw cz ec el em fl by gg gh gj gm h1 il is jj jp ldt lj lt mb mc mh ml mt nj ny obj oc op pf pi pm sa sb se sk sl sp sq t401 tmc vn wl` |
| `file` / `fileFull` / `fileXl` | Explicit paths. **Not derived** from the collection id — see the image-directory mismatch table below. `fileXl` only on landscape frames. |
| `size` | `tall` (321), `wide` (63), `full` (12), `medium` (2). `wide`/`medium`/`full` are **functionally identical** in CSS — all are `max-width: 100%` with `aspect-ratio: 4416/2944`. Only `tall` differs (`2944/4416`, capped at 560px, pairs up). |
| `favorite` | Drives `/favorites` **and** hero eligibility. |
| `homepage` | Hero eligibility **without** `/favorites`. Used once, on `ldt-fitz-roy`: Ben preferred the vertical frame of the same view (`ldt-lagoon`) for Favorites but wanted the horizontal on the homepage. Never set both on one photo. |
| `filmSimulation` | 255 set, 144 missing. See the Fujifilm MakerNote section. |
| `pairWith` | Rare (2 uses). Forces a specific photo to follow this one in the Favorites ordering. |
| `hero` | **One vestigial entry**, `id: "hero"`, pointing at `images/hero.webp`. It is excluded everywhere via `photos.filter(p => !p.hero)` and is *not* in the hero rotation. Don't build on it; don't delete `images/hero.webp` though — see below. |

The `hero` entry has no `size` key, so **always use `p.size` defensively** or filter
`!p.hero` first.

### `site-config.js` — 50 collections

Listed **oldest first**. Order is load-bearing: `interleaveByCollection` derives recency
from array index, and `collectionGrid()` reverses it so the newest month is at the top of
the panel.
A collection is placed by its **first** visit, and `monthOf()` files it under the label's first
month. Seoul (`"Oct 31-Nov 1 & 7 '26"`) sits with October even though it was revisited on Nov 7 —
Ben asked for that explicitly. Moving it to the end would split it into a second October header.
The Nov '26 Patagonia trip is six collections, in this order: `laguna-torre`,
`laguna-de-los-tres`, `piedra-del-fraile` (the Fitz Roy loop, split by leg), `el-chalten`,
`perito-moreno-el-calafate` (glacier + Laguna Nimez in one, as Ben foldered it), `buenos-aires`
(Nov 30 only — no Nov 19 frames were included).

```js
{ id: 'willow-lakes', dateLabel: "Sep 19 '26",
  placeLabel:  "Willow Lakes - Eagles Nest Wilderness, CO",  // nav text list, note bylines
  displayName: "Willow Lakes - Eagles Nest Wilderness, CO",  // byline on guestbook notes
  coords: [39.6539, -106.1506],                              // map pin
  shortLabel:  "Willow Lakes",                               // tile caption + toggle headline
  regionLabel: "Eagles Nest Wilderness, CO",                 // tile line 2 + toggle sub-line
  cover: 'images/willow-lakes/DSCF3608-cover.webp' },        // 400x600 panel tile
```

There is no colour/category field — pin colours are assigned automatically (see Map).

**`shortLabel` exists because `placeLabel` averages 30 characters and maxes at 48**
("South Arapaho Peak - Indian Peaks Wilderness, CO"). That reads fine in a wide text list
and terribly in a 152px grid cell or a headline.

**`regionLabel` is the geography with the collection name removed** — `placeLabel` starts
with the name, so displaying it under the name would repeat it. It can't be derived
reliably: stripping `shortLabel` off `placeLabel` leaves a stray `" & "` on Berthoud Pass
and Lake Bled, and Škocjan's `placeLabel` doesn't begin with its `shortLabel` at all. Hence
an explicit field.

A new collection needs `shortLabel`, `regionLabel` and `cover`.

Also in the file: `staticFilters` (favorites / all / shuffled), `series: []` with three
archived definitions under `_seriesDisabled`, `email`, `instagram`.

### Collection id ≠ image directory
Ten collections have historical directory names. **Always read paths from the data, never
construct them:**

| id | images/ directory |
|---|---|
| `apple-park` | `apple_park_photos` |
| `south-boulder` | `south-boulder-trails` |
| `eldorado` | `eldorado-state-park` |
| `ice-lake` | `ice-lake-basin` |
| `ljubljana-skofja-loka` | `ljubljana_and_skofja_loka` |
| `lake-bohinj` | `lake_bohinj` |
| `seven-lakes-valley` | `seven_lakes_valley_triglav_np` |
| `skocjan-postojna` | `skojcan_postojna` (note the typo — it's the real name) |
| `lake-bled` | `bled` |
| `geoje-hallyeohaesang` | `geoje-and-Hallyeohaesang` (note the capital H) |

---

## Image pipeline

**On this Mac (since the Dec 2026 move): `exiftool`, `cwebp`, Homebrew and `node` are NOT
installed. `sips`, `swift` and Python `Pillow` (`python3 -m pip install --user Pillow`) are.**
`sips` reads `.webp` but **cannot write it** — all WebP encoding goes through Pillow.
`Image.save(path, 'WEBP', quality=85, method=4)` is the equivalent of `cwebp -q 85`.
`python3 -I` hides the `--user` site-packages, so run Pillow scripts without `-I`.

### Four derivative tiers
| tier | long edge | quality | applies to |
|---|---|---|---|
| `-thumb.webp` | 1600 | q 85 | every photo |
| `-full.webp` | 2400 | q 85 | every photo |
| `-xl.webp` | 3200 | q 85 | landscape only (`wide`/`full`) — hero + lightbox |
| `-cover.webp` | 400×600 | q 80 | one per collection, for panel tiles |

Never upscale: a cropped export shorter than a tier's long edge ships at its own size.

### EXIF orientation — the trap
Camera originals carry orientation tag `0x0112`. `sips -Z` does **not** apply it.
- `8` → `sips -r 270`
- `6` → `sips -r 90`
- `1` → no rotation

`sips -r` rotates pixels but leaves the EXIF tag set. The WebP encoders strip EXIF, so the
shipped webp is correct — but **an intermediate JPEG preview renders sideways**. Emit
intermediates as PNG.

**`sips` can't read the tag on iCloud exports; Pillow can.** On the Nov '26 Patagonia
exports, `sips -g orientation` returned `<nil>` for every file, while Pillow's
`Image.open(f).getexif()[0x0112]` read `8` on exactly the 20 frames that were sideways (and `1`
on the rest). `sips -Z` applies the tag inconsistently, so a resized preview can look right
while the master is wrong. **Build masters with Pillow instead:**
`ImageOps.exif_transpose(Image.open(f)).convert('RGB').save(master_png)`.
Then still look: put the masters on a contact sheet that draws **raw pixels** (a ~25-line
AppKit `swift` script using `CGImageSourceCreateImageAtIndex`; scratch, recreate if gone).
The first Patagonia batch was rotated by eye and one landscape-looking sideways frame (the
refugio cat) slipped through. The tag would have caught it.

### Generating derivatives (thumb / full / xl)
Make an upright PNG master first (`ImageOps.exif_transpose`, see above), then:
```python
from PIL import Image
stem, master, out = "DSCF3591", "/path/to/DSCF3591.png", "images/willow-lakes"
im = Image.open(master).convert('RGB'); w, h = im.size; land = w > h
for name, px in (('thumb', 1600), ('full', 2400), ('xl', 3200)):
    if name == 'xl' and not land: continue
    s = min(1.0, px / max(w, h))
    r = im.resize((round(w*s), round(h*s)), Image.LANCZOS) if s < 1 else im
    r.save(f'{out}/{stem}-{name}.webp', 'WEBP', quality=85, method=4)
```

### Generating a cover (2:3 centre crop from an existing `-full.webp`)
```python
from PIL import Image
def crop(im, rw, rh):                       # centred crop to rw:rh
    w, h = im.size; cw, ch = w, w * rh // rw
    if ch > h: ch = h; cw = h * rw // rh
    l, t = (w - cw) // 2, (h - ch) // 2
    return im.crop((l, t, l + cw, t + ch))
im = Image.open('images/willow-lakes/DSCF3608-full.webp').convert('RGB')
crop(im, 2, 3).resize((400, 600), Image.LANCZOS).save(
    'images/willow-lakes/DSCF3608-cover.webp', 'WEBP', quality=80, method=4)
```
The same `crop()` with `3, 2` → `.resize((1200, 800))` → `.save(..., 'JPEG', quality=88)` makes
an OG image from an `-xl.webp`.
**Pick a `tall` photo as a cover.** Cropping a landscape to 2:3 throws away most of its
width. All 50 current covers come from tall frames.

### Reading EXIF + the Fujifilm MakerNote
`filmSimulation` used to be guessed. It is now readable. The MakerNote layout: `b"FUJIFILM"`
(8 bytes), then a uint32 LE offset to a standard TIFF IFD — but **every value offset inside
is relative to the MakerNote start, not the TIFF header**, which is why generic EXIF
walkers miss it. Tag `0x1401` = FilmMode, `0x1003` = Saturation (encodes B&W/Acros, and
overrides FilmMode when monochrome, since FilmMode stays 0).

`0x800` = Classic Negative, which is what Ben shoots almost exclusively.

The parser is scratch — recreate if gone. With Pillow it's short: `x =
Image.open(f).getexif().get_ifd(0x8769)` gives `0x9003` (timestamp), `0x829d` (f-number),
`0x829a` (exposure), `0x8827` (ISO) and `0x927c` (the raw MakerNote bytes). Walk the MakerNote
IFD for type-3 (uint16) tags `0x1401` and `0x1003`.

**Photos that have been cropped or re-exported lose the MakerNote.** So did *every* Nov 5–7 '26
Korea original (Jeonju, Byeonsan, Naejangsan, Seoul's second visit), uncropped ones included —
likely a transfer path that strips it. Six cropped Patagonia frames and one uncropped
(DSCF5373) did too, as did every Buenos Aires frame (ISO 640, uncropped `.JPG`s included). Those read `None`; the
convention is to inherit the film sim from the rest of that day's batch and say so.

### Outstanding: 144 of 399 entries have no `filmSimulation`
Deferred, not cancelled — Ben said *"push first then we can do this."* The plan: validate
the parser against entries that already record a value, then backfill and correct.
Originals still exist locally for most collections.

---

## Key behaviours in `script.js` (946 lines, all inside one IIFE)

### Hero rotation — `startHero()`, line ~120
Pool is `photos.filter(p => (p.favorite || p.homepage) && (p.size === 'full' || p.size === 'wide'))` —
currently **16 photos**, all of which have `fileXl`. Every landscape (`wide`/`full`)
carries an xl derivative, which is what a full-viewport image wants.

- Two stacked `.hero__image` layers, **neither with a `src`** in the markup. Shipping a
  placeholder meant every visitor downloaded a 1MB image that was discarded the moment
  `photos.json` resolved. `.hero`'s `#2a2a2a` background covers the gap.
- 60s hold (`HERO_HOLD_MS`), 3s crossfade (`--hero-fade`). **Keep those two in sync.**
- `.hero--intro` overrides the fade to 0.8s so the *first* photo doesn't take three
  seconds; `startHero()` removes the class after the first paint.
- Walks a **shuffled queue**, so every photo shows once per cycle and none repeats
  back-to-back across a reshuffle boundary.
- Self-scheduling `setTimeout`, not `setInterval`, so slow loads can't stack.
- Waits on `img.decode()` (with a `load`/`error` fallback) before fading, or the crossfade
  reveals a blank layer.
- `prefers-reduced-motion: reduce` → shows one photo, schedules nothing. Checked in **both**
  JS and CSS.
- Empty pool → returns before removing `hero--intro`. Harmless (nothing fades, title sits
  on the grey background) but it's the one asymmetric edge case.

### Collections panel — the main navigation
Markup comes from `templates.js`; behaviour is shared with the nav dropdown.

- `.filters__toggle` is the trigger: body font at `clamp(1.55rem, 3.2vw, 2.05rem)`, showing
  `data-short` as a headline plus `data-sub` (date · region) underneath.
- `.filters__menu.filters__panel` is the tray: 700px wide, **4 columns**, month-grouped,
  newest first. Tiles are 2:3 covers at ~152×228, captioned name / region / date.
- `.filters__modes` holds Favorites / All (Ordered) / All (Shuffled) at the top.
- **The nav "Photography" dropdown clones the panel's children** so the two can't drift.
  Children, not the element — that carries `id="filters-menu"`. Clicks delegate back to the
  original buttons, so filtering has one implementation.

Four things that will break if you're not careful:
1. **Use `e.target.closest('.filters__btn')`, never `.matches()`.** A tile click lands on
   its `<img>` or a caption `<span>`.
2. **The toggle reads `data-short`/`data-sub`, not `textContent`** — a tile's textContent
   concatenates to "Willow Lakes Sep 19 '26".
3. **Panel colours must be scoped to `.filters__panel`.** `.filters__btn` is shared, and
   unscoped light-on-dark text would wreck anything on a light background.
4. **Active state syncs via `document.querySelectorAll('.filters__btn')`**, because the nav
   copy lives outside `filtersContainer`.

### Gallery ordering
Three functions, applied in combination depending on the filter:
- `sortByCollectionReverse` — newest collection first. Used for `all` and single collections.
- `interleaveByCollection` — used for `/favorites`. Spreads adjacent photos across different
  collections while biasing recent work upward. `RECENCY_BIAS = 0.4` (0 = pure even spread,
  1 = strict newest-first). `FAVORITES_LEAD` is **empty** — Ben removed the forced top two
  (`sa-snowfield`, `mh-aspens`, still favorites) in Nov 2026, so the mix now leads. Keep the
  constant: the validation script greps for it. `FAVORITES_PINNED` (fixed 0-based slots) is
  **empty** too — `il-meadow` and `h1-iceplant` were unpinned the same day. Favorites is now pure
  recency/spread mix. Keep both constants; pinned photos skip `pairWith` if ever re-used.
- `seededShuffle` — used for `shuffled`; seeded so the order is stable within a session.
- `clusterTallPairs` — runs **last**, always. Finds each `tall` photo and pulls the next
  `tall` up beside it so portraits render two-across instead of leaving gaps.

### Theme
`body.dark` + `localStorage.theme`. Two toggle buttons, built from one factory in
`initTheme()`: one in `.nav__links` (hidden under 760px) and one in `.mobile-nav`. Which
icon shows is driven by `body.dark` in CSS, so copies can't desync. The mobile one is a
`<button>` and the overlay's dismiss handler binds only to `a`, so tapping it leaves the
menu open.

### Firebase (likes + guestbook)
Firestore, imported from gstatic CDN as an ES module. Collections: `likes/{photoId}` and
`notes`. Degrades silently — `firebaseReady` guards every call, and likes fall back to an
in-memory count. `firebase-config.js` holds public web API keys (fine to commit; access is
controlled by Firestore rules).

### Map
**Small grey dots are places with no photos here yet** (Ben's request): `places` in `site-config.js`, under the photo pins, with a key below the map. Taken from the trackers and flights: no airport changes, nothing in New Jersey, no exact spots near home.
When a place gets a collection, delete its line.

Leaflet from unpkg CDN. One pin per unique `coords` (collections sharing coords share a pin).
Pin colour comes from `PIN_COLORS` (8 earth tones) in `mapLocations`: walking collections
oldest-first, each pin takes the colour furthest from any pin already using it, so
neighbours in the Colorado cluster differ. Order-stable — a new collection never recolours
existing pins. The old per-collection `cat` field and `.map__pin--<cat>` classes are gone
(Ben disliked every nearby pin being the same colour). Dark mode inverts the tiles with a
CSS `filter`.

---

## CSS

Single 1566-line stylesheet. Theming is entirely CSS custom properties on `:root` and
`body.dark`.

**Two independent colour systems** — this is the most important thing to understand:

```
--color-bg / --color-text / --color-text-light / --color-border / --color-hover-bg
    The page. Flips light↔dark with the theme.

--color-panel-bg / -border / -text / -text-dim / -hover / -band / -shadow
    The collections tray. INVERTED relative to the page: dark tray on the light
    theme (#1c1c1c), light tray on the dark theme (#f2f2f2). All seven flip.
```

The panel needs its own variables precisely because `--color-text` moves *with* the page
while the tray moves *against* it. Every panel value is a variable — nothing hardcoded —
because a literal `rgba(255,255,255,…)` inverts backwards. Contrast is verified: body text
~15:1 both ways, dimmed text 6.1:1 light / 4.6:1 dark, both clear WCAG AA.

Breakpoints: `900px`, `760px` (nav links → hamburger; six items stop fitting below it), `700px` (×2), `690px`, `600px`, `470px`, plus
`prefers-reduced-motion`. The panel steps 4 → 3 → 2 columns at 690px and 470px, chosen so
tile width stays roughly constant rather than ballooning — **the panel caps at 700px, so it
stops shrinking above ~780px viewport, and a breakpoint above that makes tiles bigger, not
smaller.**

Fonts: Cormorant Garamond (`--font-display`) and DM Sans (`--font-body`), one Google Fonts
`@import`. The collections toggle deliberately uses the **body** font — Ben rejected the
serif there.

---

## Common tasks

### Add photos to a new collection
1. Drop originals in `images/<dir>/`. They're gitignored; only derivatives ship.
2. Read EXIF for every frame (the MakerNote parser above) — you need
   orientation, date, aperture, shutter, ISO, film sim.
3. Make upright PNG masters, **check them on a contact sheet**, then generate `-thumb`/`-full`
   for all, `-xl` for landscapes.
4. **Look at every thumbnail before writing a title.** Convert to PNG and use Read. Ben's
   titles are specific and place-aware; generic captions are obvious.
5. Append to `photos.json` preserving key order and 2-space-per-level indentation:
   ```python
   body = ",\n".join(f'    "{k}": {json.dumps(v, ensure_ascii=False)}' for k, v in e.items())
   blocks.append("  {\n" + body + "\n  }")
   head = src.rstrip()[:-1].rstrip()   # drop trailing ']'
   open(path,'w').write(head + ",\n" + ",\n".join(blocks) + "\n]\n")
   ```
6. Add the collection to `site-config.js` **at the end** (chronological), with `shortLabel`,
   `regionLabel` and `cover`.
7. Generate the 400×600 cover from a tall frame.
8. Create `<id>/index.html` — copy any existing route and edit the head. Keep the
   `photos.json` preload and `<base href="../" />`.
9. **Generate `images/og-<id>.jpg` and set the three `og:image:*` tags.** Nothing does this
   for you, and a WebP `og:image` shares with no picture at all. See the OG images section.
10. Run the validation script below.

### Favorite a photo
```python
s = open('photos.json').read()
i = s.index('"id": "wl-spires"')
key = '"size": "tall"'
j = s.index(key, i)
s = s[:j] + '"size": "tall",\n    "favorite": true' + s[j + len(key):]
open('photos.json','w').write(s)
```
Remember: a `wide`/`full` favorite also joins the hero rotation and needs `fileXl`. To put a
landscape in the rotation **without** listing it on `/favorites`, set `"homepage": true` instead.

### Naming
The representative photo for a collection is a **`cover`** (`cover:` field, `-cover.webp`).
Not "thumb" (the 1600px gallery tier) and not "hero" (the rotating full-viewport image).

---

## Validation

Run after every data change. All arrays should be empty; `orphan webp: 8` is expected and
pre-existing.

```bash
cd /Users/bensauberman/Desktop/bens_files/photography-portfolio && node -e "
const fs=require('fs'); global.window={};
eval(fs.readFileSync('site-config.js','utf8'));
const cfg=window.SITE_CONFIG;
const photos=JSON.parse(fs.readFileSync('photos.json','utf8'));
const cids=new Set(cfg.collections.map(c=>c.id));
const pcols=new Set(photos.map(p=>p.collection));
console.log('photo cols not in config:',[...pcols].filter(c=>c&&!cids.has(c)));
console.log('config cols with no photos:',[...cids].filter(c=>!pcols.has(c)));
const ids=photos.map(p=>p.id);
console.log('dup ids:',ids.filter((v,i)=>ids.indexOf(v)!==i));
let missing=[];for(const p of photos)for(const f of [p.file,p.fileFull,p.fileXl]) if(f&&!fs.existsSync(f)) missing.push(f);
console.log('missing photo files:',missing);
console.log('missing covers:',cfg.collections.filter(c=>!fs.existsSync(c.cover)).map(c=>c.id));
console.log('missing shortLabel:',cfg.collections.filter(c=>!c.shortLabel).map(c=>c.id));
console.log('missing regionLabel:',cfg.collections.filter(c=>!c.regionLabel).map(c=>c.id));
console.log('regionLabel repeating its own name:',cfg.collections.filter(c=>c.regionLabel&&c.shortLabel&&c.regionLabel.includes(c.shortLabel)).map(c=>c.id));
console.log('missing routes:',[...cids].filter(c=>!fs.existsSync(c+'/index.html')));
const used=new Set(photos.flatMap(p=>[p.file,p.fileFull,p.fileXl]).filter(Boolean));
cfg.collections.forEach(c=>used.add(c.cover));
let orph=[];
for(const d of fs.readdirSync('images',{withFileTypes:true})){ if(!d.isDirectory())continue;
  for(const f of fs.readdirSync('images/'+d.name)){const p='images/'+d.name+'/'+f;
    if(f.endsWith('.webp')&&!used.has(p)) orph.push(p);}}
console.log('orphan webp:',orph.length);
const ph=photos.filter(p=>p.size);
const src=fs.readFileSync('script.js','utf8');
function grab(n){const i=src.indexOf('function '+n);let d=0,j=src.indexOf('{',i);
  for(let k=j;k<src.length;k++){if(src[k]==='{')d++;else if(src[k]==='}'){d--;if(d===0)return src.slice(i,k+1);}}}
eval(src.match(/const RECENCY_BIAS = [^;]+;/)[0]+src.match(/const FAVORITES_LEAD = [^;]+;/)[0]+src.match(/const FAVORITES_PINNED = [^;]+;/)[0]+grab('interleaveByCollection')+grab('clusterTallPairs'));
console.log('ordering ok:',clusterTallPairs(interleaveByCollection(ph)).length);
console.log('total:',photos.length,'favorites:',photos.filter(p=>p.favorite).length,'with xl:',photos.filter(p=>p.fileXl).length);
const pool=photos.filter(p=>(p.favorite||p.homepage)&&(p.size==='full'||p.size==='wide'));
console.log('hero pool ('+pool.length+'):',pool.map(p=>p.id).join(', '));
console.log('every hero has xl:',pool.every(p=>p.fileXl));
" && node --check script.js && node --check templates.js && node --check site-config.js \
  && python3 -c "s=open('style.css').read(); print('css braces balanced:', s.count('{')==s.count('}'))"
```

**No Node on this Mac**, so the block above won't run (JavaScriptCore does, for syntax checks and small scripts:
`/System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc`). This Python equivalent covers every check
except `ordering ok` and the `node --check` syntax checks, which need Node. Say so when
reporting.

```bash
cd /Users/bensauberman/Desktop/bens_files/photography-portfolio && python3 -c "
import json, os, re, glob
cfg = open('site-config.js').read()
blk = cfg[cfg.index('collections:'):cfg.index('_seriesDisabled')]
cols = [dict(re.findall(r'(\w+): [\x27\x22]([^\x27\x22]*)[\x27\x22]', l)) for l in blk.splitlines() if re.match(r'\s*\{ id: ', l)]
photos = json.load(open('photos.json'))
cids = [c['id'] for c in cols]; pcols = {p['collection'] for p in photos if p.get('collection')}
files = lambda p: [f for f in (p.get('file'), p.get('fileFull'), p.get('fileXl')) if f]
print('collections:', len(cids))
print('photo cols not in config:', sorted(pcols - set(cids)))
print('config cols with no photos:', [c for c in cids if c not in pcols])
ids = [p['id'] for p in photos]; print('dup ids:', sorted({i for i in ids if ids.count(i) > 1}))
print('missing photo files:', [f for p in photos for f in files(p) if not os.path.exists(f)])
print('missing covers:', [c['id'] for c in cols if not os.path.exists(c.get('cover', ''))])
for k in ('shortLabel', 'regionLabel'): print('missing', k + ':', [c['id'] for c in cols if not c.get(k)])
print('regionLabel repeating its own name:', [c['id'] for c in cols if c['shortLabel'] in c['regionLabel']])
print('missing routes:', [c for c in cids if not os.path.exists(c + '/index.html')])
used = {f for p in photos for f in files(p)} | {c['cover'] for c in cols}
print('orphan webp:', sum(1 for f in glob.glob('images/*/*.webp') if f not in used))
print('total:', len(photos), 'favorites:', sum(1 for p in photos if p.get('favorite')), 'with xl:', sum(1 for p in photos if p.get('fileXl')))
pool = [p for p in photos if (p.get('favorite') or p.get('homepage')) and p.get('size') in ('full', 'wide')]
print('hero pool (%d):' % len(pool), ', '.join(p['id'] for p in pool))
print('every hero has xl:', all(p.get('fileXl') for p in pool))
s = open('style.css').read(); print('css braces balanced:', s.count('{') == s.count('}'))
"
```

Expected now: `total: 399 favorites: 65 with xl: 77`, `ordering ok: 398`, hero pool 16,
`orphan webp: 8`, 50 collections. The link-preview check below should report 71 pages (53 + 18 tracker pages).

### Link-preview check
Separate, because a broken `og:image` is invisible until someone shares the link. Catches a
WebP preview, a missing file, and dimension tags that disagree with the actual image.

```bash
cd /Users/bensauberman/Desktop/bens_files/photography-portfolio && python3 -c "
import re, glob
from PIL import Image
bad = []
pages = sorted([p for p in glob.glob('*/index.html') if not p.startswith('trackers-drafts')] + glob.glob('trackers/20*/**/index.html', recursive=True)) + ['index.html']
for path in pages:
    s = open(path).read()
    img = re.search(r'og:image\" content=\"https://bensauberman\.com/([^\"]+)\"', s)
    w = re.search(r'og:image:width\" content=\"(\d+)\"', s)
    h = re.search(r'og:image:height\" content=\"(\d+)\"', s)
    a = re.search(r'og:image:alt\" content=\"([^\"]*)\"', s)
    if not img: bad.append((path,'no og:image')); continue
    if img.group(1).endswith('.webp'): bad.append((path,'WebP preview — will not render')); continue
    if not (w and h and a): bad.append((path,'missing width/height/alt')); continue
    try: actual = Image.open(img.group(1)).size
    except Exception: bad.append((path,'file missing: '+img.group(1))); continue
    if actual != (int(w.group(1)), int(h.group(1))):
        bad.append((path, f'declared {(int(w.group(1)),int(h.group(1)))} != actual {actual}'))
print('pages:', len(pages), '| problems:', bad or 'none')
"
```

The 8 orphans are pre-existing: `buena-vista/DSCF9974`, `highway-1/DSCF9292` (the About
photo, referenced from `templates.js` not `photos.json`), `missouri-lakes/DSCF1995`,
`nyc/DSCF9782` — thumb + full each. (`highway-1/DSCF9299` used to be on this list; it is
now referenced.)

### Rendering this site locally
In the Claude desktop app the built-in browser can show it: `mirror` in `.claude/launch.json`
serves a copy from the session's scratch folder on port 8123, because the preview server can't
read the Desktop folder. Its pane repaints late when hidden, so retake a blank or
half-faded screenshot before calling it a bug. Outside the app, the limits below still apply.

The sandbox **cannot bind ports**, so no local server — `python3 -m http.server` fails with
`PermissionError: [Errno 1] Operation not permitted`. Headless Chrome also fails: it needs a
unix socket for its ProcessSingleton lock. `curl --noproxy` is blocked by a security hook.

So **visual changes cannot be self-verified. Say so plainly rather than implying you saw
it.** What you *can* do:
- Render `templates.js` output in Node by extracting the functions with `new Function(...)`
  and assert on the HTML string.
- Exercise real handlers against a stubbed DOM. A working harness lives at
  `/tmp/gridtest.js` (filters/panel/nav clone) and `/tmp/themetest.js` (theme toggles).
  Both are scratch — recreate if gone. The stub needs `classList`, `dataset`, `closest`,
  `parentElement`, `querySelector(All)` with compound selectors, and bubbling dispatch.
- Compute geometry in Python from the CSS values to catch wrapping and sizing problems.
- Convert webp to PNG with `sips` and use Read to actually look at photos.

When a harness result looks wrong, **check the harness first** — several "bugs" this project
hit were stub limitations (a naive selector parser that couldn't handle
`.filters__btn[data-filter="x"]`; a parser that only extracted `<button>` and so reported 0
month headers). Say clearly when that's what happened.

---

## Constraints and gotchas

### GitHub Pages
**1GB published-site limit, hard.** Currently **~735MB tracked (~72%)** as of Dec 2026. Every new collection
adds roughly 10–25MB. The xl tier was only approved after correcting an earlier overestimate
of repo size — don't add a tier without checking the budget.

Working tree is 1.5GB on this Mac (most camera originals did not come across in the move)
and `.git` is 690MB.

### `.gitignore` is case-insensitive on APFS
`*.jpg` matches `.JPG`. Any committed JPEG needs an explicit negation — hence
`!images/og-*.jpg`, which covers all 42 link-preview images.

**`git check-ignore -v` gives a misleading exit code on negation rules** — it printed the
`!images/og-*.jpg` rule *and* returned 0, which reads as "ignored". Verify tracking
authoritatively with `git add` then `git diff --cached --name-status`.

### zsh
- Unmatched globs error out (`no matches found`) instead of passing through. Use `find`.
- `--include=*.html` gets glob-expanded and silently breaks `grep`. Quote it.
- `while IFS= read` drops a final line with no trailing newline. Write the trailing `\n`.

### Link previews (OG tags)
Convention, applied across all 53 pages:
- root and `/all` → `Ben's Photography`
- `/favorites` → `Ben's Favorites`
- collections → `<place> — Ben's Photography`

`<title>` is deliberately name-first (`Ben Sauberman — Crested Butte`) as the tab/search
label. **Escape bare `&` in `meta content`** — a strict parser truncates the value there,
which once would have cut "Ice & Island Lakes" in half.

### OG images must be JPEG, one per route
**iMessage and other preview fetchers will not render a WebP `og:image`** — the link
appears with no picture at all. Every route therefore points at a committed JPEG:
`images/og-<collection-id>.jpg`, plus `images/og-favorites-oyster.jpg`. 51 files, ~20MB, plus seventeen
for the tracker pages (`og-trackers-*.jpg` and `og-calendar-*.jpg`).
The root page (bensauberman.com) and `/all` reuse `images/og-laguna-de-los-tres.jpg` — Ben chose it as the
site's preview in Dec 2026 — so they have no file of their own.

Every route also declares `og:image:width`, `og:image:height` and `og:image:alt`, and the
declared dimensions must match the file — 39 are landscape **1200×800**, 12 are portrait
**800×1200**.

Those 12 are the collections with no landscape photo in them. Cropping a portrait frame to
3:2 produced previews with the subject cut out entirely (Chasm Lake became an unrecognisable
band of rock wall), so they ship the full frame at 2:3 instead. Prefer a landscape source
where one exists; use the whole frame when one doesn't.

Generation, from the largest existing derivative:
```bash
sips -s format png <src>.webp --out /tmp/og.png
# centred crop to the target ratio, then exact resize, then JPEG
sips -c <cropH> <cropW> /tmp/og.png      # note: HEIGHT then WIDTH
sips -z 800 1200 /tmp/og.png             # landscape; use -z 1200 800 for portrait
sips -s format jpeg -s formatOptions 88 /tmp/og.png --out images/og-<id>.jpg
```
Changing the filename is how you bust the iMessage/Slack preview cache. Apple caches by
page URL, so an already-shared link may keep showing the old (or missing) preview for a
while regardless.

**This is not automatic.** A new route needs its OG JPEG generated and its dimension tags
written, or the link will share with no image.

### Site icon
A Fujifilm camera with a B and mountains in the lens (Ben's idea, Dec 26 2026), in light "glacier" blue (his pick over rust). Around the lens are thirteen things he does or loves: Flatirons, carabiner, skis, plane, bike, turntable, crossed hammers for West Ham (not the club's crest), apple, tent, film, trail shoe, bird, aspen leaf. `images/icon-camera.svg` is the drawing behind `apple-touch-icon.png` (180px), `images/icon-192.png` and `icon-512.png`;
the browser tab is too small for a camera, so `favicon.svg` and `favicon.ico` are a close-up of the lens. On the site itself it is one color (Ben asked for it in classy, fitting ways): `mark`, a plain camera, beside his name in both bars, and `crest`, the whole drawing, in the footer. Both are in `templates.js`, and `sports.py` copies `mark` from there. Not on the hero, where the photo is the focus.
Every page has the same four `<link>` lines at the end of its head, and `sports.py` copies them from the root `index.html` onto the tracker pages.
The PNGs and the `.ico` are screenshots of the SVGs, so remake them after a change. A new route copied from an existing one already has the lines.

### `images/hero.webp` is vestigial
It is no longer the `og:image` for anything, and it is not in the hero rotation. The only
thing still pointing at it is the dead `id: "hero"` entry in `photos.json`, which every
query filters out. It's ~1MB of tracked weight that could go — ask first.

### Git
When files are **staged**, `git checkout -- <file>` restores from the index and is a no-op
for reverting. Use `git checkout HEAD -- <file>`.

---

## Known open items

None of these are authorised — ask before starting.

- **Backfill `filmSimulation`** for the 144 entries missing it. Explicitly deferred, not
  cancelled.
- The gallery renders all 399 `<img>` at once. Batched rendering / pagination would help.
- 8 tracked `.jpeg` originals (~65MB) in `images/flatirons/` and `images/isabelle-lake/`
  slipped past `.gitignore` before the negation rules settled. `git rm --cached` would
  reclaim real budget.
- No `404.html`, `sitemap.xml`, or `robots.txt`.
- `_seriesDisabled` holds three curated cross-cutting series ("Where Water Sits Still",
  "The Ones Watching", "On the Way Up"). Revive by renaming to `series`, or delete.
  `script.js` still has the injection path; it appends into `.filters__modes`.
- 8 orphan webp files could be deleted.
- `images/screensavers/` held full-resolution copies of the hero photos, named by id, for
  desktop wallpaper. Gitignored and local only, so it **did not survive the Dec 2026 move**:
  the folder doesn't exist on this Mac. The hero pool is now 16; regenerate on request.

---

## File map

```
/
├── index.html                  root route
├── all/ favorites/             static-filter routes
├── <50 collection dirs>/       one index.html each, name == collection id
├── trackers/                   generated tracker pages (see Trackers)
├── _tools/                     sports.py + data, run after publish.py
├── _trackers-data/             every tracker's data as spreadsheets, from _tools/export.py
├── trackers-drafts/            local only, private originals + publish.py
├── site-config.js              window.SITE_CONFIG
├── templates.js                markup generation, replaces #app
├── script.js                   ES module, all behaviour
├── photos.json                 399 photos
├── style.css                   single stylesheet
├── firebase-config.js          Firestore keys (public)
├── serve.sh                    python3 -m http.server, default port 8000
├── live.sh                    serve.sh plus auto-pull of a cloud session's branch
├── CNAME                       bensauberman.com
├── CLAUDE.md
└── images/
    ├── hero.webp               vestigial — nothing references it but dead JSON
    ├── og-favorites-oyster.jpg /favorites link preview
    ├── og-<collection-id>.jpg  50 link previews, one per collection
    ├── screensavers/           gitignored full-res hero copies
    └── <50 collection dirs>/   *.JPG originals (gitignored)
                                *-thumb/-full/-xl/-cover.webp (committed)
```
