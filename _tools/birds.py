"""Square photos for the Bird log, cut from Ben's own pictures. python3 _tools/birds.py, then sports.py.
crop in birds.json is the middle of the bird (across, down) and the width of the square, all as shares of the photo."""
import json, os
from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); P = {p['id']: p for p in json.load(open(os.path.join(R, 'photos.json')))}
for b in json.load(open(os.path.join(R, '_tools/birds.json'))):
    if 'photo' not in b: continue
    p = P[b['photo']]; im = Image.open(os.path.join(R, p.get('fileXl') or p['fileFull'])).convert('RGB'); w, h = im.size
    x, y, s = b['crop']; s = min(round(s * w), w, h); l = min(max(round(x * w - s / 2), 0), w - s); t = min(max(round(y * h - s / 2), 0), h - s)
    im.crop((l, t, l + s, t + s)).resize((720, 720), Image.LANCZOS).save(os.path.join(R, 'images/trackers/birds/%s.webp' % b['name'].lower().replace(' ', '-')), 'WEBP', quality=82, method=4)
    print(b['name'], s)
