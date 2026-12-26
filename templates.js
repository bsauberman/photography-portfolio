// Body markup templates. Each function returns an HTML string built from SITE_CONFIG.
// Only pages that use <div id="app"></div> in their <body> get rendered by these.
// Legacy pages (with existing content) are left alone so this refactor is non-destructive.

const templates = (() => {
  const cfg = window.SITE_CONFIG;

  // The site icon in one color, drawn from images/icon-camera.svg: a plain camera for the bars, the whole thing for the footer
  const mark = '<svg class="mark" viewBox="20 84 472 330" aria-hidden="true" fill="currentColor" fill-rule="evenodd"><path d="M46 88H98V118H46ZM404 84H466V118H404ZM20 144Q20 118 46 118H466Q492 118 492 144V386Q492 412 466 412H46Q20 412 20 386ZM119 265a137 137 0 1 0 274 0a137 137 0 1 0 -274 0Z"/><path transform="translate(135 135) scale(.5)" d="M84 72H282C362 72 404 112 404 166C404 212 374 240 326 250C392 258 434 296 434 350C434 408 386 440 300 440H84V424H128V88H84ZM206 90H270C314 90 330 122 330 166C330 212 308 242 262 242H206ZM206 260H276C332 260 356 294 356 348C356 398 330 422 280 422H206Z"/></svg>';
  const crest = '<svg class="crest" viewBox="20 68 472 396" aria-hidden="true"><path fill="currentColor" opacity=".5" d="M46 92H92V120H46ZM412 88H466V120H412ZM20 144Q20 118 46 118H466Q492 118 492 144V180H20Z"/><path fill="currentColor" d="M20 190H492V386Q492 412 466 412H46Q20 412 20 386Z"/><rect x="430" y="136" width="42" height="24" rx="4" class="gf"/><circle cx="48" cy="148" r="9" class="gf"/><circle cx="256" cy="266" r="198" class="gf"/><circle cx="256" cy="266" r="186" fill="currentColor"/><g class="gf" transform="translate(256.0 112.0) scale(0.49)"><path d="M-58 38L-30 -18L-22 -14L-8 38ZM-20 38L4 -46L13 -40L30 38ZM20 38L36 -12L43 -8L58 38Z"/><path d="M-22 -14L-28 38M13 -40L8 38M43 -8L41 38" stroke="currentColor" stroke-width="5" fill="none"/></g><g class="gf" transform="translate(327.6 129.6) scale(0.49)"><path d="M-10 -40C6 -52 28 -38 24 -16L12 28C6 48 -26 44 -24 20L-20 -22C-19 -32 -16 -36 -10 -40Z" fill="none" class="gs" stroke-width="11"/><path d="M12 -8L34 -2" stroke="currentColor" stroke-width="6"/></g><g class="gf" transform="translate(382.7 178.5) scale(0.49)"><g transform="rotate(24)"><g transform="translate(-11 3)"><g transform="rotate(0)"><path  d="M-7 56V-40C-7 -52 -4 -60 0 -62C4 -60 7 -52 7 -40V56Z"/><path d="M-7 -4H7M-7 14H7" stroke="currentColor" stroke-width="5"/></g></g><g transform="translate(9 -3)"><g transform="rotate(0)"><path  d="M-7 56V-40C-7 -52 -4 -60 0 -62C4 -60 7 -52 7 -40V56Z"/><path d="M-7 -4H7M-7 14H7" stroke="currentColor" stroke-width="5"/></g></g></g><g transform="rotate(-34)"><path d="M0 -50V50" stroke="currentColor" stroke-width="15"/><path d="M0 -50V52" class="gs" stroke-width="6"/><path d="M-5 -52H5V-34H-5Z"/><path d="M-11 38H11" class="gs" stroke-width="6"/></g></g><g class="gf" transform="translate(408.9 247.4) scale(0.49)"><path transform="rotate(45)" d="M0 -52C7 -52 8 -40 8 -30V-14L48 14V26L8 12V32L22 42V50L0 44L-22 50V42L-8 32V12L-48 26V14L-8 -14V-30C-8 -40 -7 -52 0 -52Z"/></g><g class="gf" transform="translate(400.0 320.6) scale(0.49)"><g fill="none" class="gs" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"><circle cx="-28" cy="16" r="19"/><circle cx="28" cy="16" r="19"/><path d="M-28 16L-12 -16H18L-2 16ZM-2 16L-16 -26M-24 -27H-8M28 16L15 -28H26"/></g></g><g class="gf" transform="translate(358.1 381.3) scale(0.49)"><g transform="scale(.9)"><path fill-rule="evenodd" d="M-44 -38H44Q50 -38 50 -32V32Q50 38 44 38H-44Q-50 38 -50 32V-32Q-50 -38 -44 -38Z"/><circle cx="-13" r="29" fill="currentColor"/><circle cx="-13" r="21" class="gf"/><circle cx="-13" r="8" fill="currentColor"/><path d="M36 -26V6L18 20" fill="none" stroke="currentColor" stroke-width="6"/><circle cx="36" cy="-24" r="7" fill="currentColor"/></g></g><g class="gf" transform="translate(292.9 415.5) scale(0.49)"><g transform="rotate(-42)"><path d="M-5 -34H5V50H-5Z"/><path d="M-24 -50H14L26 -42V-32L14 -26H-24Z"/></g><g stroke="currentColor" stroke-width="5"></g><g transform="scale(-1 1)"><g transform="rotate(-42)"><path d="M-5 -34H5V50H-5Z"/><path d="M-24 -50H14L26 -42V-32L14 -26H-24Z"/></g></g></g><g class="gf" transform="translate(219.1 415.5) scale(0.49)"><path d="M0 -22C10 -28 26 -30 36 -16C24 -8 22 12 40 20C34 38 22 50 12 48C4 46 -2 46 -10 48C-24 50 -42 22 -40 0C-38 -24 -16 -30 0 -22Z"/><path d="M0 -29C0 -42 8 -50 20 -52C20 -40 12 -30 0 -29Z"/></g><g class="gf" transform="translate(153.9 381.3) scale(0.49)"><g transform="scale(.94)"><path d="M0 -36L50 38H-50Z"/><path d="M0 -6L18 38H-18Z" fill="currentColor"/><path d="M-9 -48L0 -34L9 -48" fill="none" class="gs" stroke-width="7"/></g></g><g class="gf" transform="translate(112.0 320.6) scale(0.49)"><path d="M-46 -10H46V42H-46Z"/><path d="M-48 -20L40 -44L44 -28L-44 -4Z"/><path d="M-30 -26L-20 -12M-6 -33L4 -18M18 -39L28 -25" stroke="currentColor" stroke-width="7"/></g><g class="gf" transform="translate(103.1 247.4) scale(0.49)"><path d="M-46 -26C-36 -18 -24 -20 -18 -32L-6 -34C4 -10 22 0 40 2C50 4 50 16 48 20H-48C-52 4 -50 -12 -46 -26Z"/><path d="M-48 26H48V34H40L36 40H26L22 34H10L6 40H-6L-10 34H-22L-26 40H-38L-42 34H-48Z"/><path d="M-2 -14L-14 -8M8 -4L-4 3" stroke="currentColor" stroke-width="6"/></g><g class="gf" transform="translate(129.3 178.5) scale(0.49)"><g transform="translate(-3 0) scale(.88)"><path d="M-52 -22L-34 -30C-28 -42 -10 -42 -6 -28C-2 -16 16 -12 30 4L54 30L26 24C14 34 -4 36 -16 28C-32 18 -34 0 -34 -18Z"/><path d="M-12 -4C-2 14 12 16 28 12" fill="none" stroke="currentColor" stroke-width="5"/><circle cx="-22" cy="-26" r="4" fill="currentColor"/><path d="M-6 30V48M8 30V48" class="gs" stroke-width="5"/></g></g><g class="gf" transform="translate(184.4 129.6) scale(0.49)"><path d="M0 -48C10 -30 42 -24 42 4C42 24 20 30 0 26C-20 30 -42 24 -42 4C-42 -24 -10 -30 0 -48Z"/><path d="M0 -22V26M0 10L20 -6M0 10L-20 -6" stroke="currentColor" stroke-width="5" fill="none"/><path d="M0 24C0 36 4 42 10 50" class="gs" stroke-width="7" fill="none"/></g><circle cx="256" cy="266" r="122" class="gf"/><clipPath id="lens"><circle cx="256" cy="266" r="122"/></clipPath><g clip-path="url(#lens)"><path transform="translate(0 -26)" d="M110 430V366L166 300L206 344L286 246L338 316L362 292L410 346V430Z" fill="currentColor" opacity=".32"/><path transform="translate(150 154) scale(.41)" fill="currentColor" fill-rule="evenodd" d="M84 72H282C362 72 404 112 404 166C404 212 374 240 326 250C392 258 434 296 434 350C434 408 386 440 300 440H84V424H128V88H84ZM206 90H270C314 90 330 122 330 166C330 212 308 242 262 242H206ZM206 260H276C332 260 356 294 356 348C356 398 330 422 280 422H206Z"/></g></svg>';

  function nav() {
    return `
      <nav class="nav nav--hero">
        <a href="#" class="nav__name">${mark}Ben Sauberman</a>
        <ul class="nav__links">
          <li><a href="#work">Photography</a></li>
          <li><a href="trackers/">Trackers</a></li>
          <li><a href="#map-section">Map</a></li>
          <li><a href="#about">About</a></li>
          <li><a href="#notes">Notes</a></li>
        </ul>
        <button class="nav__hamburger" aria-label="Menu">
          <span></span><span></span><span></span>
        </button>
      </nav>
      <div class="mobile-nav">
        <a href="#work">Photography</a>
        <a href="trackers/">Trackers</a>
        <a href="#map-section">Map</a>
        <a href="#about">About</a>
        <a href="#notes">Notes</a>
      </div>
    `;
  }

  function hero() {
    // Two stacked layers so script.js can crossfade between them. Neither carries a
    // src: shipping a placeholder meant every visitor downloaded a 1MB image that was
    // replaced as soon as photos.json resolved. The .hero background covers the gap.
    return `
      <section class="hero hero--intro">
        <img class="hero__image" alt="" fetchpriority="high" />
        <img class="hero__image" alt="" fetchpriority="high" />
        <div class="hero__overlay"></div>
        <div class="hero__content">
          <h1 class="hero__title">Ben Sauberman</h1>
          <p class="hero__subtitle">Landscape &amp; Trail Photography</p>
        </div>
        <div class="hero__scroll">
          <span>Scroll</span>
          <div class="hero__scroll-line"></div>
        </div>
      </section>
    `;
  }

  const MONTHS = ['January','February','March','April','May','June','July',
                  'August','September','October','November','December'];
  const MONTH_NUM = { Jan:1, Feb:2, Mar:3, Apr:4, May:5, Jun:6,
                      Jul:7, Aug:8, Sep:9, Oct:10, Nov:11, Dec:12 };

  function esc(s) {
    return String(s).replace(/&/g, '&amp;').replace(/"/g, '&quot;')
                    .replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }

  // data-short is the headline the closed toggle shows; data-sub is the small line
  // under it. Split rather than one data-label because the toggle is a display-serif
  // headline now, and the full "Sep 19 '26 - Willow Lakes - Eagles Nest Wilderness, CO"
  // would wrap across three lines at that size.
  function filterButton(id, label, active = false, primary = false) {
    return `<button class="filters__btn${active ? ' filters__btn--active' : ''}${primary ? ' filters__btn--primary' : ''}" data-filter="${id}" data-short="${esc(label)}" data-sub="">${esc(label)}</button>`;
  }

  // A collection tile: cover, short name, region, date. Still a .filters__btn, so the
  // existing click/active-state handling in script.js applies unchanged.
  function filterTile(c) {
    const short = c.shortLabel || c.placeLabel;
    // regionLabel deliberately omits the collection name — placeLabel starts with it,
    // so showing that here would repeat the line above.
    const region = c.regionLabel || '';
    const sub = region ? `${c.dateLabel} · ${region}` : c.dateLabel;
    return `<button class="filters__btn filters__tile" data-filter="${c.id}" data-short="${esc(short)}" data-sub="${esc(sub)}">
              <img class="filters__tile-img" src="${c.cover}" alt="" loading="lazy" decoding="async" width="400" height="600" />
              <span class="filters__tile-name">${esc(short)}</span>
              <span class="filters__tile-region">${esc(region)}</span>
              <span class="filters__tile-date">${esc(c.dateLabel)}</span>
            </button>`;
  }

  // "Jun 19-20 '26" / "Aug 11 & 17 '26" -> { month: 6, year: "26" }. Reading the year
  // off the label rather than hardcoding it keeps 2027 trips from reading "'26".
  function monthOf(dateLabel) {
    const m = dateLabel.match(/^([A-Za-z]{3})/);
    const y = dateLabel.match(/'(\d{2})\s*$/);
    return { month: m ? MONTH_NUM[m[1]] : null, year: y ? y[1] : '' };
  }

  function collectionGrid() {
    // Reversed so the newest collections come first.
    const dated = [...cfg.collections].reverse();
    const out = [];
    let lastKey = null;
    for (const c of dated) {
      const { month, year } = monthOf(c.dateLabel);
      const key = `${year}-${month}`;
      if (month && key !== lastKey) {
        out.push(`<p class="filters__month-header">${MONTHS[month - 1]} &rsquo;${year}</p>`);
        lastKey = key;
      }
      out.push(filterTile(c));
    }
    return out.join('\n            ');
  }

  function work() {
    const modeBtns = cfg.staticFilters.map(f =>
      filterButton(f.id, f.label, f.id === 'all', true)
    ).join('\n            ');
    const seriesBtns = cfg.series.map(s => filterButton(s.id, s.label)).join('\n            ');

    return `
      <section id="work" class="section">
        <p class="section__label">Selected Work</p>
        <div class="filters">
          <button class="filters__toggle" id="filters-toggle" aria-expanded="false">
            <span class="filters__current">All Collections</span>
            <span class="filters__chevron"></span>
            <span class="filters__sub"></span>
          </button>
          <div class="filters__menu filters__panel" id="filters-menu">
            <div class="filters__modes">
            ${modeBtns}
            ${seriesBtns}
            </div>
            <div class="filters__grid">
            ${collectionGrid()}
            </div>
          </div>
        </div>
        <div id="gallery" class="gallery"></div>
      </section>
    `;
  }

  function about() {
    return `
      <section id="about" class="section about">
        <p class="section__label">About</p>
        <div class="about__inner">
          <a class="about__photo-link" href="images/highway-1/DSCF9292-full.webp" target="_blank">
            <img class="about__photo" src="images/highway-1/DSCF9292-thumb.webp" alt="Ben Sauberman" loading="lazy" />
          </a>
          <div>
            <p class="about__text">
              Ben Sauberman is a software engineer and outdoor enthusiast based in Boulder, Colorado.
              He shoots on a Fujifilm X-E4 with a 27mm pancake lens and a 50-230mm zoom; a light
              kit to capture adventures on the trail and road.
            </p>
            <p class="about__gear">Fujifilm X-E4 · Fujinon XF 27mm F2.8 R WR · Fujinon XC 50-230mm F4.5-6.7</p>
            <p class="about__follow">Follow along on Instagram
              <a class="about__follow-link" href="https://instagram.com/${cfg.instagram}" target="_blank" rel="noopener">@${cfg.instagram}</a>
            </p>
          </div>
        </div>
      </section>
    `;
  }

  function mapSection() {
    return `
      <section id="map-section" class="section map-section">
        <p class="section__label">Map</p>
        <div id="map" class="map"></div>
        <div class="map__key">
          <span><i class="map__pin" style="background:#b5603c"></i>Photos</span>
          <span><i class="map__dot"></i>Been there, no photos yet</span>
        </div>
      </section>
    `;
  }

  function notes() {
    return `
      <section id="notes" class="section notes">
        <p class="section__label">Notes</p>
        <form class="notes__form" id="notes-form">
          <input class="notes__input notes__input--name" type="text" placeholder="Your name" maxlength="50" />
          <textarea class="notes__input notes__input--message" placeholder="Leave a note..." maxlength="500" rows="3"></textarea>
          <button class="notes__submit" type="submit">Post</button>
        </form>
        <div class="notes__list" id="notes-list"></div>
      </section>
    `;
  }

  function footer() {
    return `
      <footer class="footer">
        <div class="footer__inner">
          <div class="footer__brand">
            ${crest}
            <span class="footer__copy">&copy; 2026 Ben Sauberman</span>
            <span class="footer__tagline">Shot on Fujifilm X-E4</span>
          </div>
          <a class="footer__link" href="mailto:${cfg.email}">${cfg.email}</a>
          <a class="footer__link" href="https://instagram.com/${cfg.instagram}" target="_blank" rel="noopener">@${cfg.instagram}</a>
        </div>
      </footer>
    `;
  }

  function lightbox() {
    return `
      <div class="lightbox">
        <button class="lightbox__close">&times;</button>
        <button class="lightbox__nav lightbox__nav--prev">&lsaquo;</button>
        <div class="lightbox__content">
          <img class="lightbox__img" src="" alt="" />
          <div class="lightbox__info">
            <p class="lightbox__title"></p>
            <p class="lightbox__details"></p>
            <button class="lightbox__like" id="lightbox-like">
              <svg class="lightbox__like-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/>
              </svg>
              <span class="lightbox__like-count" id="lightbox-like-count"></span>
            </button>
          </div>
        </div>
        <button class="lightbox__nav lightbox__nav--next">&rsaquo;</button>
      </div>
    `;
  }

  function renderInto(mountEl) {
    mountEl.outerHTML = [
      nav(),
      hero(),
      work(),
      mapSection(),
      about(),
      notes(),
      footer(),
      lightbox(),
    ].join('\n');
  }

  return { renderInto };
})();

// If this page opted into templated rendering, do it now — before script.js runs.
(function () {
  const mount = document.getElementById('app');
  if (mount) templates.renderInto(mount);
})();
