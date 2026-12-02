// Single source of truth for collections, series, nav, footer, and about metadata.
// Change something here and it propagates across every route on the site.
// The HTML files own their per-route <head> (title + OG tags) — everything else is built at runtime.

const SITE_CONFIG = {
  // ─── Collections (chronological order — dropdown auto-groups by month) ───
  // dateLabel is what shows in the dropdown; displayName is what shows next to a note author.
  // coords are the map pin location; cat controls the pin color (coast/boulder/mountain/urban/pnw).
  collections: [
    { id: 'highway-1',    dateLabel: "May 13 '26",    placeLabel: "Highway 1, CA",                  displayName: "Highway 1, CA",                     coords: [37.1820, -122.3933], shortLabel: "Highway 1", regionLabel: "CA", cover: 'images/highway-1/DSCF9286-cover.webp' },
    { id: 'apple-park',   dateLabel: "May 14 '26",    placeLabel: "Apple Park - Cupertino, CA",     displayName: "Apple Park - Cupertino, CA",        coords: [37.3349, -122.0090], shortLabel: "Apple Park", regionLabel: "Cupertino, CA", cover: 'images/apple_park_photos/DSCF9416-cover.webp' },
    { id: 'orange-county',dateLabel: "May 16 '26",    placeLabel: "Orange County, CA",              displayName: "Orange County, CA",                 coords: [33.4734, -117.7136], shortLabel: "Orange County", regionLabel: "CA", cover: 'images/orange-county/DSCF9534-cover.webp' },
    { id: 'south-boulder',dateLabel: "May 18 '26",    placeLabel: "South Boulder - Boulder, CO",    displayName: "South Boulder - Boulder, CO",       coords: [40.0150, -105.2705], shortLabel: "South Boulder", regionLabel: "Boulder, CO", cover: 'images/south-boulder-trails/DSCF9650-cover.webp' },
    { id: 'nyc',          dateLabel: "May 22 '26",    placeLabel: "Manhattan - New York City, NY",                   displayName: "Manhattan - New York City, NY",                      coords: [40.7549, -73.9840],  shortLabel: "Manhattan", regionLabel: "New York City, NY", cover: 'images/nyc/DSCF9734-cover.webp' },
    { id: 'buena-vista',  dateLabel: "May 29-30 '26", placeLabel: "Buena Vista, CO",                displayName: "Buena Vista, CO",                   coords: [38.8425, -106.1311], shortLabel: "Buena Vista", regionLabel: "CO", cover: 'images/buena-vista/DSCF0003-cover.webp' },
    { id: 'green-mtn',    dateLabel: "Jun 4 '26",     placeLabel: "Green Mountain - Boulder, CO",   displayName: "Green Mountain - Boulder, CO",      coords: [40.0150, -105.2705], shortLabel: "Green Mountain", regionLabel: "Boulder, CO", cover: 'images/green-mtn/DSCF0251-cover.webp' },
    { id: 'eldorado',     dateLabel: "Jun 7 '26",     placeLabel: "Eldorado Canyon - Eldorado Springs, CO", displayName: "Eldorado Canyon - Eldorado Springs, CO", coords: [39.9316, -105.2963], shortLabel: "Eldorado Canyon", regionLabel: "Eldorado Springs, CO", cover: 'images/eldorado-state-park/DSCF0305-cover.webp' },
    { id: 'mesa-trail',   dateLabel: "Jun 10 '26",    placeLabel: "Mesa Trail - Boulder, CO",       displayName: "Mesa Trail - Boulder, CO",          coords: [40.0150, -105.2705], shortLabel: "Mesa Trail", regionLabel: "Boulder, CO", cover: 'images/mesa-trail/DSCF0320-cover.webp' },
    { id: 'flatirons',    dateLabel: "Jun 14 '26",    placeLabel: "Flatirons - Boulder, CO",        displayName: "Flatirons - Boulder, CO",           coords: [40.0150, -105.2705], shortLabel: "Flatirons", regionLabel: "Boulder, CO", cover: 'images/flatirons/DSCF0395-cover.webp' },
    { id: 'chicago-basin',dateLabel: "Jun 19-20 '26", placeLabel: "Chicago Basin - Silverton, CO",  displayName: "Chicago Basin - Silverton, CO",     coords: [37.5940, -107.6187], shortLabel: "Chicago Basin", regionLabel: "Silverton, CO", cover: 'images/chicago-basin/DSCF0583-cover.webp' },
    { id: 'ice-lake',     dateLabel: "Jun 22 '26",    placeLabel: "Ice & Island Lakes - Silverton, CO", displayName: "Ice & Island Lakes - Silverton, CO", coords: [37.8094, -107.7723], shortLabel: "Ice & Island Lakes", regionLabel: "Silverton, CO", cover: 'images/ice-lake-basin/DSCF1179-cover.webp' },
    { id: 'olympic-np',   dateLabel: "Jun 28-30 '26", placeLabel: "Seven Lakes Basin - Olympic NP, WA", displayName: "Seven Lakes Basin - Olympic NP, WA", coords: [47.9683, -123.4983], shortLabel: "Seven Lakes Basin", regionLabel: "Olympic NP, WA", cover: 'images/olympic-np/DSCF1494-cover.webp' },
    { id: 'squamish',     dateLabel: "Jul 1-4 '26",   placeLabel: "Squamish, BC",                   displayName: "Squamish, BC",                      coords: [49.7016, -123.1558], shortLabel: "Squamish", regionLabel: "BC", cover: 'images/squamish/DSCF1721-cover.webp' },
    { id: 'vancouver',    dateLabel: "Jul 5 '26",     placeLabel: "Vancouver, BC",                  displayName: "Vancouver, BC",                     coords: [49.2827, -123.1207], shortLabel: "Vancouver", regionLabel: "BC", cover: 'images/vancouver/DSCF1906-cover.webp' },
    { id: 'mallory-cave', dateLabel: "Jul 10 '26",    placeLabel: "Mallory Cave - Boulder, CO",     displayName: "Mallory Cave - Boulder, CO",        coords: [40.0150, -105.2705], shortLabel: "Mallory Cave", regionLabel: "Boulder, CO", cover: 'images/mallory-cave/DSCF1956-cover.webp' },
    { id: 'missouri-lakes', dateLabel: "Jul 11-12 '26", placeLabel: "Missouri Lakes - Holy Cross Wilderness, CO", displayName: "Missouri Lakes - Holy Cross Wilderness, CO", coords: [39.4430, -106.4830], shortLabel: "Missouri Lakes", regionLabel: "Holy Cross Wilderness, CO", cover: 'images/missouri-lakes/DSCF2017-cover.webp' },
    { id: 'cheyenne-mtn-zoo', dateLabel: "Jul 18 '26", placeLabel: "Cheyenne Mountain Zoo - Colorado Springs, CO", displayName: "Cheyenne Mountain Zoo - Colorado Springs, CO", coords: [38.7639, -104.8547], shortLabel: "Cheyenne Mountain Zoo", regionLabel: "Colorado Springs, CO", cover: 'images/cheyenne-mtn-zoo/DSCF2104-cover.webp' },
    { id: 'crater-lakes',   dateLabel: "Jul 26 '26",    placeLabel: "Crater Lakes - James Peak Wilderness, CO", displayName: "Crater Lakes - James Peak Wilderness, CO", coords: [39.9089, -105.6672], shortLabel: "Crater Lakes", regionLabel: "James Peak Wilderness, CO", cover: 'images/crater-lakes/DSCF2177-cover.webp' },
    { id: 'isabelle-lake',  dateLabel: "Jul 30 '26",    placeLabel: "Lake Isabelle - Indian Peaks Wilderness, CO", displayName: "Lake Isabelle - Indian Peaks Wilderness, CO", coords: [40.0733, -105.6167], shortLabel: "Lake Isabelle", regionLabel: "Indian Peaks Wilderness, CO", cover: 'images/isabelle-lake/DSCF2180-cover.webp' },
    { id: 'berthoud-pass-and-trestle', dateLabel: "Aug 1 '26", placeLabel: "Berthoud Pass & Trestle - Winter Park, CO", displayName: "Berthoud Pass & Trestle - Winter Park, CO", coords: [39.7981, -105.7772], shortLabel: "Berthoud Pass", regionLabel: "Winter Park, CO", cover: 'images/berthoud-pass-and-trestle/DSCF2242-cover.webp' },
    { id: 'jurassic-park',  dateLabel: "Aug 2 '26",     placeLabel: "Jurassic Park - Estes Park, CO", displayName: "Jurassic Park - Estes Park, CO",   coords: [40.3092, -105.6183], shortLabel: "Jurassic Park", regionLabel: "Estes Park, CO", cover: 'images/jurassic-park/DSCF2393-cover.webp' },
    { id: 'south-arapahoe-peak', dateLabel: "Aug 7 '26", placeLabel: "South Arapaho Peak - Indian Peaks Wilderness, CO", displayName: "South Arapaho Peak - Indian Peaks Wilderness, CO", coords: [40.0308, -105.6483], shortLabel: "South Arapaho Peak", regionLabel: "Indian Peaks Wilderness, CO", cover: 'images/south-arapahoe-peak/DSCF2491-cover.webp' },
    { id: 'sky-pond',       dateLabel: "Aug 8 '26",     placeLabel: "Sky Pond - Rocky Mountain NP, CO", displayName: "Sky Pond - Rocky Mountain NP, CO", coords: [40.2789, -105.6714], shortLabel: "Sky Pond", regionLabel: "Rocky Mountain NP, CO", cover: 'images/sky-pond/DSCF2586-cover.webp' },
    { id: 'ljubljana-skofja-loka', dateLabel: "Aug 11 '26", placeLabel: "Ljubljana & Škofja Loka, Slovenia", displayName: "Ljubljana & Škofja Loka, Slovenia", coords: [46.0569, 14.5058], shortLabel: "Ljubljana & Škofja Loka", regionLabel: "Slovenia", cover: 'images/ljubljana_and_skofja_loka/DSCF2600-cover.webp' },
    { id: 'lake-bohinj',    dateLabel: "Aug 12 '26",    placeLabel: "Lake Bohinj - Triglav NP, Slovenia", displayName: "Lake Bohinj - Triglav NP, Slovenia", coords: [46.2800, 13.8800], shortLabel: "Lake Bohinj", regionLabel: "Triglav NP, Slovenia", cover: 'images/lake_bohinj/DSCF2681-cover.webp' },
    { id: 'seven-lakes-valley', dateLabel: "Aug 13-15 '26", placeLabel: "Seven Lakes Valley - Triglav NP, Slovenia", displayName: "Seven Lakes Valley - Triglav NP, Slovenia", coords: [46.3200, 13.7900], shortLabel: "Seven Lakes Valley", regionLabel: "Triglav NP, Slovenia", cover: 'images/seven_lakes_valley_triglav_np/DSCF2845-cover.webp' },
    { id: 'piran',          dateLabel: "Aug 15-16 '26", placeLabel: "Piran, Slovenia",                displayName: "Piran, Slovenia",                   coords: [45.5285, 13.5683], shortLabel: "Piran", regionLabel: "Slovenia", cover: 'images/piran/DSCF3072-cover.webp' },
    { id: 'skocjan-postojna', dateLabel: "Aug 15 & 17 '26", placeLabel: "Škocjan Caves & Predjama, Slovenia", displayName: "Škocjan Caves & Predjama, Slovenia", coords: [45.6636, 13.9900], shortLabel: "Škocjan & Predjama", regionLabel: "Slovenia", cover: 'images/skojcan_postojna/DSCF3144-cover.webp' },
    { id: 'lake-bled',      dateLabel: "Aug 11 & 17 '26", placeLabel: "Lake Bled & Vintgar Gorge, Slovenia", displayName: "Lake Bled & Vintgar Gorge, Slovenia", coords: [46.3625, 14.0936], shortLabel: "Lake Bled", regionLabel: "Slovenia", cover: 'images/bled/DSCF3176-cover.webp' },
    { id: 'chasm-lake',     dateLabel: "Aug 29 '26",    placeLabel: "Chasm Lake - Rocky Mountain NP, CO", displayName: "Chasm Lake - Rocky Mountain NP, CO", coords: [40.2589, -105.5878], shortLabel: "Chasm Lake", regionLabel: "Rocky Mountain NP, CO", cover: 'images/chasm-lake/DSCF3211-cover.webp' },
    { id: 'crested-butte',  dateLabel: "Sep 4-6 '26",   placeLabel: "Crested Butte, CO",              displayName: "Crested Butte, CO",                 coords: [38.8697, -106.9878], shortLabel: "Crested Butte", regionLabel: "CO", cover: 'images/crested-butte/DSCF3441-cover.webp' },
    { id: 'chihuahua-lake', dateLabel: "Sep 12-13 '26", placeLabel: "Chihuahua Lake, CO",             displayName: "Chihuahua Lake, CO",                coords: [39.6075, -105.8622], shortLabel: "Chihuahua Lake", regionLabel: "Summit County, CO", cover: 'images/chihuahua-lake/DSCF3490-cover.webp' },
    { id: 'willow-lakes',   dateLabel: "Sep 19 '26",    placeLabel: "Willow Lakes - Eagles Nest Wilderness, CO", displayName: "Willow Lakes - Eagles Nest Wilderness, CO", coords: [39.6539, -106.1506], shortLabel: "Willow Lakes", regionLabel: "Eagles Nest Wilderness, CO", cover: 'images/willow-lakes/DSCF3608-cover.webp' },
    { id: 'mills-haiyaha-dream-emerald-lakes', dateLabel: "Oct 3 '26", placeLabel: "Mills, Haiyaha, Dream & Emerald Lakes - Rocky Mountain NP, CO", displayName: "Mills, Haiyaha, Dream & Emerald Lakes - Rocky Mountain NP, CO", coords: [40.3010, -105.6560], shortLabel: "Mills to Emerald Lake", regionLabel: "Rocky Mountain NP, CO", cover: 'images/mills-haiyaha-dream-emerald-lakes/DSCF3778-cover.webp' },
    { id: 'millburn', dateLabel: "Oct 26-29 '26", placeLabel: "Millburn, NJ", displayName: "Millburn, NJ", coords: [40.7410, -74.2930], shortLabel: "Millburn", regionLabel: "New Jersey", cover: 'images/millburn/DSCF4165-cover.webp' },
    { id: 'seoul', dateLabel: "Oct 31-Nov 1 & 7 '26", placeLabel: "Seoul, South Korea", displayName: "Seoul, South Korea", coords: [37.5665, 126.9780], shortLabel: "Seoul", regionLabel: "South Korea", cover: 'images/seoul/DSCF4624-cover.webp' },
    { id: 'golgulsa', dateLabel: "Nov 2 '26", placeLabel: "Golgulsa Temple - Gyeongju, South Korea", displayName: "Golgulsa Temple - Gyeongju, South Korea", coords: [35.8180, 129.4560], shortLabel: "Golgulsa", regionLabel: "Gyeongju, South Korea", cover: 'images/golgulsa/DSCF4249-cover.webp' },
    { id: 'gyeongju', dateLabel: "Nov 2-3 '26", placeLabel: "Gyeongju, South Korea", displayName: "Gyeongju, South Korea", coords: [35.8562, 129.2247], shortLabel: "Gyeongju", regionLabel: "South Korea", cover: 'images/gyeongju/DSCF4347-cover.webp' },
    { id: 'busan', dateLabel: "Nov 3-4 '26", placeLabel: "Busan, South Korea", displayName: "Busan, South Korea", coords: [35.1796, 129.0756], shortLabel: "Busan", regionLabel: "South Korea", cover: 'images/busan/DSCF4394-cover.webp' },
    { id: 'geoje-hallyeohaesang', dateLabel: "Nov 4 '26", placeLabel: "Geoje & Hallyeohaesang NP, South Korea", displayName: "Geoje & Hallyeohaesang NP, South Korea", coords: [34.8600, 128.5300], shortLabel: "Geoje & Hallyeohaesang", regionLabel: "South Korea", cover: 'images/geoje-and-Hallyeohaesang/DSCF4447-cover.webp' },
    { id: 'jeonju', dateLabel: "Nov 5 '26", placeLabel: "Jeonju, South Korea", displayName: "Jeonju, South Korea", coords: [35.8150, 127.1490], shortLabel: "Jeonju", regionLabel: "South Korea", cover: 'images/jeonju/DSCF4491-cover.webp' },
    { id: 'byeonsan', dateLabel: "Nov 5-6 '26", placeLabel: "Byeonsan Peninsula - Buan, South Korea", displayName: "Byeonsan Peninsula - Buan, South Korea", coords: [35.6500, 126.5300], shortLabel: "Byeonsan", regionLabel: "Buan, South Korea", cover: 'images/byeonsan/DSCF4507-cover.webp' },
    { id: 'naejangsan', dateLabel: "Nov 6 '26", placeLabel: "Naejangsan National Park - Jeongeup, South Korea", displayName: "Naejangsan National Park - Jeongeup, South Korea", coords: [35.4870, 126.8900], shortLabel: "Naejangsan", regionLabel: "Jeongeup, South Korea", cover: 'images/naejangsan/DSCF4572-cover.webp' },
    { id: 'laguna-torre', dateLabel: "Nov 20-21 '26", placeLabel: "Laguna Torre - Los Glaciares NP, Argentina", displayName: "Laguna Torre - Los Glaciares NP, Argentina", coords: [-49.3260, -73.0300], shortLabel: "Laguna Torre", regionLabel: "Los Glaciares NP, Argentina", cover: 'images/laguna-torre/DSCF4999-cover.webp' },
    { id: 'laguna-de-los-tres', dateLabel: "Nov 21-22 '26", placeLabel: "Laguna de los Tres - Los Glaciares NP, Argentina", displayName: "Laguna de los Tres - Los Glaciares NP, Argentina", coords: [-49.2720, -73.0080], shortLabel: "Laguna de los Tres", regionLabel: "Los Glaciares NP, Argentina", cover: 'images/laguna-de-los-tres/DSCF5326-cover.webp' },
    { id: 'piedra-del-fraile', dateLabel: "Nov 22-23 '26", placeLabel: "Piedra del Fraile - Valle Eléctrico, Argentina", displayName: "Piedra del Fraile - Valle Eléctrico, Argentina", coords: [-49.1750, -72.9900], shortLabel: "Piedra del Fraile", regionLabel: "Valle Eléctrico, Argentina", cover: 'images/piedra-del-fraile/DSCF5489-cover.webp' },
    { id: 'el-chalten', dateLabel: "Nov 25-27 '26", placeLabel: "El Chaltén, Argentina", displayName: "El Chaltén, Argentina", coords: [-49.3315, -72.8863], shortLabel: "El Chaltén", regionLabel: "Santa Cruz, Argentina", cover: 'images/el-chalten/DSCF5713-cover.webp' },
    { id: 'perito-moreno-el-calafate', dateLabel: "Nov 28-29 '26", placeLabel: "Perito Moreno Glacier & Laguna Nimez - El Calafate, Argentina", displayName: "Perito Moreno Glacier & Laguna Nimez - El Calafate, Argentina", coords: [-50.4700, -73.0400], shortLabel: "Perito Moreno & El Calafate", regionLabel: "Santa Cruz, Argentina", cover: 'images/perito-moreno-el-calafate/DSCF5861-cover.webp' },
    { id: 'buenos-aires', dateLabel: "Nov 30 '26", placeLabel: "Buenos Aires, Argentina", displayName: "Buenos Aires, Argentina", coords: [-34.6037, -58.3816], shortLabel: "Buenos Aires", regionLabel: "Argentina", cover: 'images/buenos-aires/DSCF6097-cover.webp' },
  ],

  // ─── Series (curated cross-cutting themes) — currently hidden ───
  // To bring back, rename `_seriesDisabled` to `series` (and comment out the empty array).
  series: [],
  _seriesDisabled: [
    {
      id: 'series-water',
      label: 'Where Water Sits Still',
      note: 'Alpine tarns, glacial lakes, and the pockets of stillness found above treeline.',
      photoIds: [
        'op-1440', 'il-ice-lake', 'il-meadow', 'cb-glacial-lake', 'cb-left-twin',
        'op-1543', 'op-1476', 'op-1528', 'op-1494', 'il-island-lake',
        'il-island-overlook', 'bv-cottonwood'
      ],
    },
    {
      id: 'series-wildlife',
      label: 'The Ones Watching',
      note: "Encounters where the camera wasn't the only thing paying attention.",
      photoIds: [
        'bv-goat-outcrop', 'bv-goats-pair', 'bv-goat-sky', 'bv-goat-trees',
        'bv-bighorns', 'oc-seagulls', 'oc-seagull', 'oc-sandpiper',
        'op-1537', 'sq-1688', 'cb-camp-1', 'cb-camp-2'
      ],
    },
    {
      id: 'series-ascent',
      label: 'On the Way Up',
      note: 'The approach — trails, switchbacks, and the quiet miles before the view.',
      photoIds: [
        'bv-summit-silhouette', 'bv-descending', 'oc-canyon', 'oc-switchbacks',
        'il-approach', 'mt-meadow-trail', 'mt-trail-rocks', 'sb-trailhead',
        'op-1246', 'sq-1666', 'fl-flatiron', 'fl-boulder-overlook'
      ],
    },
  ],

  // ─── Static filter entries (always at top of dropdown) ───
  staticFilters: [
    { id: 'favorites', label: "Ben's Favorites" },
    { id: 'all', label: 'All (Ordered)' },
    { id: 'shuffled', label: 'All (Shuffled)' },
  ],

  // ─── Contact ───
  email: 'bsauberman@gmail.com',
  instagram: 'bensauberman',
};

// Expose on window so both classic and module scripts can access it.
window.SITE_CONFIG = SITE_CONFIG;
