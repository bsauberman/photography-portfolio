"""Everything the trackers know, as one folder per page with spreadsheets: python3 _tools/export.py
Writes _trackers-data/ from the site's own data. Private to Ben: git ignores the folder. His own copy is the "Trackers data" folder in his Google Drive.
The "Put ... here" folders are for his own files (Slopes, Letterboxd, Last.fm, screenshots)."""
import csv, json, os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(R, '_trackers-data')
def J(f): return json.load(open(os.path.join(R, '_tools', f), encoding='utf-8'))
def var(page, name):
    s = open(os.path.join(R, 'trackers/2026', page, 'index.html'), encoding='utf-8').read(); s = s[re.search(r'const %s ?= ?' % name, s).end():]
    return json.JSONDecoder().raw_decode(s)[0]
def out(path, head, rows):
    p = os.path.join(OUT, path); os.makedirs(os.path.dirname(p), exist_ok=True); rows = [['' if c is None else c for c in r] for r in rows]
    assert all(len(r) == len(head) for r in rows), path
    with open(p, 'w', newline='', encoding='utf-8-sig') as f: w = csv.writer(f); w.writerow(head); w.writerows(rows)
    print('%5d  %s' % (len(rows), path))
def drop(path): os.makedirs(os.path.join(OUT, path), exist_ok=True)
mins = lambda s: round(s / 60) if s else ''
a = open(os.path.join(R, '_tools/activities.js'), encoding='utf-8').read(); CAL = json.JSONDecoder().raw_decode(a[a.index('{'):])[0]['calendar']
early, past = J('early.json'), J('past.json')

# Activities
out('Climbing/Pitches.csv', ['Date', 'Route', 'Crag', 'Area', 'State', 'Rope', 'Style', 'Ascent', 'Grade', 'Length (ft)', 'Finished', 'Stars'],
    [[p[k] for k in ('Date', 'Name', 'Crag', 'Area', 'State', 'Rope', 'Style', 'Ascent', 'Grade', 'Length', 'Completed', 'MyStars')] for p in sorted(var('climbing', 'DATA'), key=lambda p: p['Date'])])
out('Climbing/Outdoor days before pitches were logged.csv', ['Date', 'Crag', 'Area', 'Kind'], [[p['Date'], p['Crag'], p['Area'], p['Kind']] for p in sorted(var('climbing', 'EARLY'), key=lambda p: p['Date'])])
out('Climbing/Gym days.csv', ['Date', 'Minutes'], [[d, m] for d, m in sorted(var('climbing', 'INDOOR').items())])
sl = J('slopes.json'); have = {x['date'] for x in sl}
ski = [[x['date'], x['mountain'], x['runs'], x['vert'], x['mph']] for x in sl] + [[d, '', '', '', ''] for d in sorted({c['date'] for c in CAL if 'Skiing' in c['all']} | set(early['ski_days'])) if d not in have]
out('Skiing/Ski days.csv', ['Date', 'Mountain', 'Runs', 'Vertical (ft)', 'Top speed (mph)'], sorted(ski, key=lambda r: r[0])); drop('Skiing/Put Slopes files here')
def outing(L, *more): return [[x['date'], x.get('name', ''), x.get('place', '')] + [m(x) for m in more] + [round(x['miles'], 2), round(x['ft']) if x.get('ft') else '', mins(x.get('seconds'))] for x in sorted(L, key=lambda x: x['date'])]
out('Running/Runs.csv', ['Date', 'Name', 'Place', 'Trail or road', 'Miles', 'Climb (ft)', 'Minutes'], outing(early['run'] + past['run'] + J('running_2026.json'), lambda x: {True: 'trail', False: 'road'}.get(x.get('trail'), '')))
out('Hiking/Hikes.csv', ['Date', 'Name', 'Place', 'Backpacking trip', 'Miles', 'Climb (ft)', 'Minutes'], outing(early['hike'] + past['hike'] + J('hiking_2026.json'), lambda x: x.get('trip')))
out('Biking/Rides (no e-bike).csv', ['Date', 'Name', 'Place', 'Road, gravel or mountain', 'Miles', 'Climb (ft)', 'Minutes'], outing(early['ride'] + past['ride'] + J('biking_2026.json')['rides'], lambda x: x.get('kind', 'road')))
lift = {x['date']: x.get('min') for x in early['lift']}
def lm(c):
    for s in c['say']:
        m = re.match(r'Lifted for (?:(\d+) h)? ?(?:(\d+) min)?', s)
        if m: return int(m[1] or 0) * 60 + int(m[2] or 0) or ''
for c in CAL:
    if 'Lifting' in c['all'] and not lift.get(c['date']): lift[c['date']] = lm(c)
out('Lifting/Lifts.csv', ['Date', 'Minutes'], sorted(lift.items()))

# Entertainment
G = dict(folk='Folk & country', rock='Rock', pop='Pop', edm='Electronic', rap='Hip-hop')
out('Concerts/Concerts.csv', ['Date', 'Artist', 'Openers', 'Venue', 'State', 'Kind of music', 'Festival', 'Favorite'],
    [[s['d'], s['act'], ', '.join(s.get('op') or []), s['venue'], s['state'], G[s['g']], 'yes' if s['fest'] else '', 'yes' if s['fav'] else ''] for s in sorted(var('concerts', 'SHOWS'), key=lambda s: (s['d'], s['n']))])
W = dict(h='Home', t='Theater', p='Plane', x='70mm IMAX', i='IMAX', s='Someone else’s home')
films = {(f['s'], f['d']): f for f in J('movies_past.json') + J('movies_2026.json') + J('movies_after.json')}.values()
out('Movies/Movies.csv', ['Date watched', 'Film', 'Year', 'My stars', 'Where', 'Director', 'Minutes', 'Letterboxd average'],
    [[f['d'], f['t'], f['y'], f.get('r'), f.get('o') or W.get(f.get('w'), ''), ', '.join(f['dir']), f.get('m'), f.get('a')] for f in sorted(films, key=lambda f: f['d'])]); drop('Movies/Put Letterboxd exports here')
my, al = J('music_years.json'), J('music_albums.json'); ys = [y for y in my if y != 'all']
out('Music/Plays each year.csv', ['Year', 'Plays', 'Artists'], [[y, my[y]['plays'], my[y]['artists']] for y in ys] + [[2026, al['row']['plays'], al['row']['artists']]])
out('Music/Top artists each year (to 2025).csv', ['Year', 'Rank', 'Artist', 'Plays', 'Top song'], [[y, i + 1, t[0], t[2], t[3]] for y in ys for i, t in enumerate(my[y]['top'])])
out('Music/Top albums each month (2023 on).csv', ['Month', 'Rank', 'Album', 'Artist', 'Plays'],
    [['%d-%02d' % (r['year'], m + 1), i + 1, *al['names'][t[0]], t[1]] for r in [*al['rows'].values(), al['row']] for m, L in enumerate(r['months']) for i, t in enumerate(L)]); drop('Music/Put Last.fm exports here')
out('Books/Books.csv', ['Date finished', 'Title', 'Author', 'My stars'], [[b['date'], b['title'], b['author'], b['stars']] for b in sorted(J('books_2026.json'), key=lambda b: b['date'])])
hm = lambda g: 1 if g['home'] is None else g['home']                  # a neutral field has no home team
gs = [g for k, v in J('games.json').items() if k != 'colors' for g in v]
out('Games/Games.csv', ['Date', 'League', 'Away team', 'Away score', 'Home team', 'Home score', 'Stadium', 'Place', 'Neutral field'],
    [[g['date'], g['league'], g['teams'][1 - hm(g)][1], g['teams'][1 - hm(g)][2], g['teams'][hm(g)][1], g['teams'][hm(g)][2], g['venue'], g['place'], 'yes' if g['home'] is None else ''] for g in sorted(gs, key=lambda g: g['date'])]); drop('Games/Put screenshots here')
out('Cube/Cube times.csv', ['Date', 'Solve', 'Time'], [[d, i + 1, t] for d, L in J('cube.json')['days'] for i, t in enumerate(L)])
out('Flights/Flights.csv', ['Date', 'From', 'To', 'Airline', 'Miles', 'Hours'], sorted(([*f[:6]] for f in J('flights.json')['flights']), key=lambda r: r[0][:7])); drop('Flights/Put itineraries here')

open(os.path.join(OUT, 'START HERE.txt'), 'w', encoding='utf-8').write('''TRACKERS DATA

One folder per page, with a spreadsheet of everything on the site so far.
A copy for looking things up. New things go in the Trackers data folder in Google Drive.
This folder stays on your computer. It is never uploaded to GitHub.

TO ADD SOMETHING
Open any Claude session on this project and say it, for example:
  "saw Caamp at Mission Ballroom Friday"
  "finished Dune, 4 stars"

You tell Claude    concerts, games, books, climbing pitches, where you watched a film
You send a file    Slopes files, game screenshots, Last.fm exports, flights booked through work
Claude gets        runs, hikes, rides, lifts, climbing and ski days (Strava), films (Letterboxd), flights (Gmail)

KEEPING YOUR FILES
The "Put ... here" folders are for your own copies. Nothing deletes or changes what you put there.
''')
