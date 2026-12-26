import { initializeApp } from 'https://www.gstatic.com/firebasejs/11.7.1/firebase-app.js';
import {
  getFirestore, doc, getDoc, setDoc, updateDoc, increment,
  collection, addDoc, query, orderBy, limit, onSnapshot
} from 'https://www.gstatic.com/firebasejs/11.7.1/firebase-firestore.js';

let db = null;
let firebaseReady = false;

try {
  if (typeof FIREBASE_CONFIG !== 'undefined' && FIREBASE_CONFIG.apiKey !== 'YOUR_API_KEY') {
    const app = initializeApp(FIREBASE_CONFIG);
    db = getFirestore(app);
    firebaseReady = true;
  }
} catch (e) {
  // Firebase not configured — likes/notes will be local-only
}

function getLiked() {
  try { return JSON.parse(localStorage.getItem('liked') || '{}'); } catch { return {}; }
}

function setLiked(photoId) {
  const liked = getLiked();
  liked[photoId] = true;
  localStorage.setItem('liked', JSON.stringify(liked));
}

const likeCounts = {};

async function fetchLikeCount(photoId) {
  if (!firebaseReady) return likeCounts[photoId] || 0;
  try {
    const snap = await getDoc(doc(db, 'likes', photoId));
    const count = snap.exists() ? snap.data().count : 0;
    likeCounts[photoId] = count;
    return count;
  } catch {
    return likeCounts[photoId] || 0;
  }
}

async function toggleLike(photoId) {
  const liked = getLiked();
  if (liked[photoId]) return likeCounts[photoId] || 0;

  setLiked(photoId);
  likeCounts[photoId] = (likeCounts[photoId] || 0) + 1;

  if (firebaseReady) {
    const ref = doc(db, 'likes', photoId);
    try {
      const snap = await getDoc(ref);
      if (snap.exists()) {
        await updateDoc(ref, { count: increment(1) });
      } else {
        await setDoc(ref, { count: 1 });
      }
    } catch { /* fail silently */ }
  }

  return likeCounts[photoId];
}

document.addEventListener('DOMContentLoaded', () => {
  const nav = document.querySelector('.nav');
  const hero = document.querySelector('.hero');
  const gallery = document.getElementById('gallery');
  const filtersContainer = document.querySelector('.filters');
  const lightbox = document.querySelector('.lightbox');
  const lightboxImg = document.querySelector('.lightbox__img');
  const lightboxTitle = document.querySelector('.lightbox__title');
  const lightboxDetails = document.querySelector('.lightbox__details');
  const lightboxLikeBtn = document.getElementById('lightbox-like');
  const lightboxLikeCount = document.getElementById('lightbox-like-count');
  const hamburger = document.querySelector('.nav__hamburger');
  const mobileNav = document.querySelector('.mobile-nav');
  const notesForm = document.getElementById('notes-form');
  const notesList = document.getElementById('notes-list');

  let photos = [];
  let galleryPhotos = [];
  let currentLightboxIndex = -1;

  // Series data derived from SITE_CONFIG (single source of truth).
  const seriesMembers = (function () {
    const out = {};
    (window.SITE_CONFIG?.series || []).forEach(s => { out[s.id] = s.photoIds; });
    return out;
  })();

  const seriesInfo = (function () {
    const out = {};
    (window.SITE_CONFIG?.series || []).forEach(s => { out[s.id] = { label: s.label, note: s.note }; });
    return out;
  })();

  fetch('photos.json')
    .then(r => r.json())
    .then(data => {
      photos = data;
      startHero();
      initMap();

      const initialFilter = getCollectionFromPath();
      const btn = filtersContainer.querySelector(`[data-filter="${initialFilter}"]`);
      if (btn) { btn.click(); return; }

      galleryPhotos = clusterTallPairs(sortByCollectionReverse(photos.filter(p => !p.hero)));
      renderGallery(galleryPhotos);
      observeGallery();
    });

  // Hero rotation. Holds each photo for HERO_HOLD_MS, then crossfades to the next
  // over the CSS --hero-fade duration. Keep the two in sync if you change either.
  const HERO_HOLD_MS = 60000;
  const reduceMotion = window.matchMedia?.('(prefers-reduced-motion: reduce)');

  function startHero() {
    const heroEl = document.querySelector('.hero');
    if (!heroEl) return;
    const layers = [...heroEl.querySelectorAll('.hero__image')];
    // full/wide are the landscape sizes, and they're exactly the ones carrying an
    // -xl derivative — which is what a full-viewport image wants.
    // `homepage` puts a photo in the rotation without listing it on /favorites.
    const pool = photos.filter(p => (p.favorite || p.homepage) && (p.size === 'full' || p.size === 'wide'));
    if (layers.length < 2 || pool.length === 0) return;

    // Walk a shuffled queue rather than picking at random each time, so every photo
    // gets shown once per cycle instead of the same one recurring by chance.
    let queue = [];
    let showing = null;
    function pick() {
      if (queue.length === 0) {
        queue = pool.slice().sort(() => Math.random() - 0.5);
        // A reshuffle can otherwise repeat the photo that's already up.
        if (queue.length > 1 && queue[0] === showing) queue.push(queue.shift());
      }
      showing = queue.shift();
      return showing;
    }

    // Wait for pixels before fading, or the crossfade reveals an empty layer.
    function ready(img) {
      if (img.decode) return img.decode().catch(() => {});
      return new Promise(done => {
        img.addEventListener('load', done, { once: true });
        img.addEventListener('error', done, { once: true });
      });
    }

    let back = 0;
    function show(photo) {
      const layer = layers[back];
      layer.src = photo.fileXl || photo.fileFull || photo.file;
      layer.alt = photo.title || '';
      return ready(layer).then(() => {
        layers.forEach((l, i) => l.classList.toggle('hero__image--active', i === back));
        back = 1 - back;
      });
    }

    show(pick()).then(() => {
      heroEl.classList.remove('hero--intro');
      if (pool.length < 2 || reduceMotion?.matches) return;
      (function loop() {
        setTimeout(() => show(pick()).then(loop), HERO_HOLD_MS);
      })();
    });
  }

  function updateSeriesNote(filter) {
    const info = seriesInfo[filter];
    let note = document.getElementById('series-note');
    if (info) {
      if (!note) {
        note = document.createElement('div');
        note.id = 'series-note';
        note.className = 'series-note';
        const gallery = document.getElementById('gallery');
        gallery.parentNode.insertBefore(note, gallery);
      }
      note.innerHTML = `
        <p class="series-note__label">Series</p>
        <p class="series-note__title">${info.label}</p>
        <p class="series-note__body">${info.note}</p>
      `;
      note.style.display = 'block';
    } else if (note) {
      note.style.display = 'none';
    }
  }

  // Month headers are emitted by templates.js as part of the collection grid, and the
  // nav dropdown clones that markup — so nothing groups them at runtime any more.
  const initialMenu = document.getElementById('filters-menu');
  if (initialMenu) {
    // Series are view modes, so they sit with Favorites/All above the grid — if any exist.
    const seriesEntries = Object.entries(seriesInfo);
    const modes = initialMenu.querySelector('.filters__modes');
    if (seriesEntries.length > 0 && modes) {
      seriesEntries.forEach(([id, info]) => {
        const btn = document.createElement('button');
        btn.className = 'filters__btn';
        btn.dataset.filter = id;
        btn.dataset.short = info.label;
        btn.dataset.sub = '';
        btn.textContent = info.label;
        modes.appendChild(btn);
      });
    }
  }

  // Dark mode toggle — injected into nav next to Notes, remembers preference
  (function initTheme() {
    const stored = localStorage.getItem('theme');
    if (stored === 'dark') document.body.classList.add('dark');

    function setTheme() {
      const isDark = document.body.classList.toggle('dark');
      localStorage.setItem('theme', isDark ? 'dark' : 'light');
    }

    // Which icon shows is driven by body.dark in CSS, so every copy of this button
    // stays in sync without being told about the others.
    function makeToggle(extraClass) {
      const toggle = document.createElement('button');
      toggle.className = extraClass ? `theme-toggle ${extraClass}` : 'theme-toggle';
      toggle.type = 'button';
      toggle.setAttribute('aria-label', 'Toggle dark mode');
      toggle.innerHTML = `
        <svg class="theme-toggle__moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
          <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>
        </svg>
        <svg class="theme-toggle__sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
          <circle cx="12" cy="12" r="4"/>
          <path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41"/>
        </svg>
      `;
      toggle.addEventListener('click', setTheme);
      return toggle;
    }

    // Desktop: in the nav links row, after Notes.
    const notesLink = document.querySelector('.nav a[href="#notes"]');
    if (notesLink) {
      const li = document.createElement('li');
      li.className = 'nav__theme-item';
      li.appendChild(makeToggle());
      notesLink.parentElement.parentElement.appendChild(li);
    }

    // Mobile: the nav links row is display:none under 760px, which took the only
    // toggle with it — so the hamburger overlay needs its own.
    const mobileNav = document.querySelector('.mobile-nav');
    if (mobileNav) {
      mobileNav.appendChild(makeToggle('theme-toggle--mobile'));
    }
  })();

  function renderGallery(items) {
    gallery.innerHTML = '';
    let i = 0;
    while (i < items.length) {
      const photo = items[i];
      const sizeClass = photo.size || 'medium';
      const nextPhoto = items[i + 1];
      const nextSize = nextPhoto ? (nextPhoto.size || 'medium') : '';

      // Pair consecutive portrait photos side by side
      if (sizeClass === 'tall' && nextSize === 'tall') {
        const pair = document.createElement('div');
        pair.className = 'gallery__pair';

        pair.appendChild(createGalleryItem(photo, i, true));
        pair.appendChild(createGalleryItem(nextPhoto, i + 1, true));
        gallery.appendChild(pair);
        i += 2;
      } else {
        gallery.appendChild(createGalleryItem(photo, i, false));
        i++;
      }
    }

    function createGalleryItem(photo, index, paired) {
      const sizeClass = photo.size || 'medium';
      const item = document.createElement('div');
      item.className = `gallery__item gallery__item--${sizeClass}`;
      item.dataset.index = index;

      const liked = getLiked();
      const isLiked = liked[photo.id] ? ' gallery__like--liked' : '';

      // Let high-DPR screens pull the larger derivative. These files already exist, so
      // the only new cost is the -xl tier: -thumb is 1600px on the long edge, -full is
      // 2400px, -xl is 3200px (landscape only, since portraits never render wider than
      // ~784px). Portrait frames are 1066w/1600w, landscape 1600w/2400w/3200w.
      const isTall = sizeClass === 'tall';
      const candidates = [
        [photo.file, isTall ? 1066 : 1600],
        [photo.fileFull, isTall ? 1600 : 2400],
        [photo.fileXl, 3200],
      ].filter(([f]) => f);
      const srcsetAttr = candidates.length > 1
        ? `srcset="${candidates.map(([f, w]) => `${f} ${w}w`).join(', ')}"`
        : '';
      // Rendered width, mirroring the CSS: .section pads 24-64px per side and .gallery
      // caps at 1600px. Paired portraits split that in half (32px gap), except under
      // 600px where .gallery__pair stacks and tall items go full width.
      const sizesAttr = !isTall
        ? 'sizes="(max-width: 700px) calc(100vw - 48px), (max-width: 1728px) calc(100vw - 128px), 1600px"'
        : paired
          ? 'sizes="(max-width: 600px) calc(100vw - 48px), (max-width: 1728px) calc((100vw - 160px) / 2), 784px"'
          : 'sizes="(max-width: 600px) calc(100vw - 48px), (max-width: 900px) 80vw, 560px"';

      item.innerHTML = `
        <img
          class="gallery__img"
          src="${photo.file}"
          ${srcsetAttr}
          ${sizesAttr}
          alt="${photo.title}"
          loading="lazy"
          onerror="this.outerHTML='<div class=\\'gallery__placeholder\\'>${photo.title}</div>'"
        />
        <div class="gallery__meta">
          <div class="gallery__meta-top">
            <div>
              <div class="gallery__meta-location">${photo.location || ''}</div>
              <div class="gallery__meta-date">${photo.date || ''}</div>
            </div>
            <button class="gallery__like${isLiked}" data-photo-id="${photo.id}" aria-label="Like">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/>
              </svg>
              <span class="gallery__like-count" data-count-id="${photo.id}"></span>
            </button>
          </div>
        </div>
      `;

      const likeBtn = item.querySelector('.gallery__like');
      likeBtn.addEventListener('click', async (e) => {
        e.stopPropagation();
        const count = await toggleLike(photo.id);
        likeBtn.classList.add('gallery__like--liked');
        item.querySelector(`[data-count-id="${photo.id}"]`).textContent = count || '';
      });

      fetchLikeCount(photo.id).then(count => {
        const el = item.querySelector(`[data-count-id="${photo.id}"]`);
        if (el) el.textContent = count || '';
      });

      item.addEventListener('click', () => openLightbox(index));
      return item;
    }
  }

  function observeGallery() {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('gallery__item--visible');
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.1 });

    document.querySelectorAll('.gallery__item').forEach(item => observer.observe(item));
  }

  // Filters
  const basePath = window.location.pathname.includes('/photography-portfolio')
    ? '/photography-portfolio' : '';

  function getCollectionFromPath() {
    const path = window.location.pathname
      .replace(basePath, '')
      .replace(/^\//, '')
      .replace(/\/$/, '');
    if (!path) return 'favorites';
    return filterMap[path] ? path : 'favorites';
  }

  let activeCollection = 'all';

  // Build filterMap from SITE_CONFIG (single source of truth).
  const filterMap = (function buildFilterMap() {
    const map = {
      'all': () => true,
      'shuffled': () => true,
      'favorites': p => p.favorite === true,
    };
    (window.SITE_CONFIG?.collections || []).forEach(c => {
      map[c.id] = p => p.collection === c.id;
    });
    (window.SITE_CONFIG?.series || []).forEach(s => {
      const ids = new Set(s.photoIds);
      map[s.id] = p => ids.has(p.id);
    });
    return map;
  })();

  function sortByCollectionReverse(items) {
    const order = [];
    const seen = new Set();
    for (const p of items) {
      if (!seen.has(p.collection)) {
        seen.add(p.collection);
        order.push(p.collection);
      }
    }
    order.reverse();
    return order.flatMap(c => items.filter(p => p.collection === c));
  }

  let shuffleSeed = 0;

  function seededShuffle(items) {
    const arr = [...items];
    let s = shuffleSeed || 1;
    const rand = () => {
      s = (s * 9301 + 49297) % 233280;
      return s / 233280;
    };
    for (let i = arr.length - 1; i > 0; i--) {
      const j = Math.floor(rand() * (i + 1));
      [arr[i], arr[j]] = [arr[j], arr[i]];
    }
    return arr;
  }

  // Pull tall photos into pairs. If a tall is followed by a non-tall,
  // hunt ahead for the next tall and bring it adjacent (non-talls between
  // shift to just after the pair). Preserves order otherwise.
  function clusterTallPairs(items) {
    const result = [];
    const remaining = [...items];
    while (remaining.length > 0) {
      const photo = remaining.shift();
      result.push(photo);
      if ((photo.size || 'medium') === 'tall') {
        const nextTallIdx = remaining.findIndex(p => (p.size || 'medium') === 'tall');
        if (nextTallIdx !== -1) {
          result.push(remaining.splice(nextTallIdx, 1)[0]);
        }
      }
    }
    return result;
  }

  // Spread photos so adjacent ones come from different collections, while biasing
  // recent collections toward the top. RECENCY_BIAS 0 = pure even spread (old behavior),
  // 1 = strict newest-first. 0.4 keeps the mix varied but surfaces new work early.
  const RECENCY_BIAS = 0.4;

  // Photos pinned to the front of Favorites, in this order. Everything else follows
  // the blended recency/spread ordering below. Empty = no forced lead.
  const FAVORITES_LEAD = [];
  // Photos held at fixed 0-based slots, e.g. { 'some-id': 7 }. Empty = none.
  const FAVORITES_PINNED = {};

  function interleaveByCollection(items) {
    const groups = {};
    for (const p of items) {
      if (!groups[p.collection]) groups[p.collection] = [];
      groups[p.collection].push(p);
    }
    // Collections are listed oldest-first in site-config, so a higher index is newer.
    const chronology = (window.SITE_CONFIG?.collections || []).map(c => c.id);
    const newest = Math.max(chronology.length - 1, 1);
    const total = items.length;
    const positioned = [];
    Object.keys(groups).forEach((col, colIdx) => {
      const rank = chronology.indexOf(col);
      const recency = rank === -1 ? 0 : rank / newest; // 1 = newest collection
      groups[col].forEach((p, idx) => {
        const spread = ((idx + 0.5) * (total / groups[col].length)) / total;
        const blended = (1 - RECENCY_BIAS) * spread + RECENCY_BIAS * (1 - recency);
        positioned.push({ photo: p, pos: blended * total + colIdx * 0.001 });
      });
    });
    positioned.sort((a, b) => a.pos - b.pos);
    let result = positioned.map(x => x.photo);

    // Honor explicit pairWith: move the target right after the requesting photo.
    // Skip when either side is pinned to the lead — the pin wins.
    for (const item of [...result]) {
      if (!item.pairWith) continue;
      const pinned = id => FAVORITES_LEAD.includes(id) || id in FAVORITES_PINNED;
      if (pinned(item.id) || pinned(item.pairWith)) continue;
      const itemIdx = result.findIndex(p => p.id === item.id);
      const targetIdx = result.findIndex(p => p.id === item.pairWith);
      if (targetIdx === -1 || itemIdx === -1) continue;
      if (Math.abs(targetIdx - itemIdx) === 1) continue;
      const target = result.splice(targetIdx, 1)[0];
      const newItemIdx = result.findIndex(p => p.id === item.id);
      result.splice(newItemIdx + 1, 0, target);
    }

    // Pull the pinned leads to the front, preserving FAVORITES_LEAD order
    const leads = [];
    FAVORITES_LEAD.forEach(id => {
      const i = result.findIndex(p => p.id === id);
      if (i !== -1) leads.push(result.splice(i, 1)[0]);
    });
    result = leads.concat(result);

    // Then drop the pinned photos into their slots, lowest slot first so earlier
    // insertions don't shift later ones.
    const pins = Object.entries(FAVORITES_PINNED)
      .map(([id, slot]) => ({ slot, photo: result.find(p => p.id === id) }))
      .filter(x => x.photo)
      .sort((a, b) => a.slot - b.slot);
    result = result.filter(p => !(p.id in FAVORITES_PINNED));
    pins.forEach(({ slot, photo }) => result.splice(slot, 0, photo));
    return result;
  }

  filtersContainer.addEventListener('click', (e) => {
    // closest(), not matches() — a tile click usually lands on its <img> or <span>.
    const clicked = e.target.closest('.filters__btn');
    if (!clicked || !filtersContainer.contains(clicked)) return;
    const filter = clicked.dataset.filter;
    activeCollection = filter;

    const path = filter === 'all' ? basePath + '/all'
               : filter === 'favorites' ? basePath + '/'
               : basePath + '/' + filter;
    history.pushState(null, '', path);

    // document-wide, not just filtersContainer: the nav dropdown holds a cloned copy
    // of these buttons and has to show the same active collection.
    document.querySelectorAll('.filters__btn').forEach(btn => {
      btn.classList.toggle('filters__btn--active', btn.dataset.filter === filter);
    });

    const toggleLabel = filtersContainer.querySelector('.filters__current');
    const toggleSub = filtersContainer.querySelector('.filters__sub');
    const activeBtn = filtersContainer.querySelector(`.filters__btn[data-filter="${filter}"]`);
    if (activeBtn) {
      // data-short/data-sub, not textContent — a tile's textContent bundles name and date.
      if (toggleLabel) toggleLabel.textContent = activeBtn.dataset.short || activeBtn.textContent;
      if (toggleSub) toggleSub.textContent = activeBtn.dataset.sub || '';
    }

    const menu = document.getElementById('filters-menu');
    const toggle = document.getElementById('filters-toggle');
    if (menu) menu.classList.remove('filters__menu--open');
    if (toggle) toggle.setAttribute('aria-expanded', 'false');

    const baseFiltered = photos.filter(p => !p.hero).filter(filterMap[filter] || filterMap.all);
    let filtered;
    if (filter === 'favorites') {
      filtered = interleaveByCollection(baseFiltered);
    } else if (filter === 'shuffled') {
      if (!shuffleSeed) shuffleSeed = Math.floor(Date.now() % 1000000);
      filtered = seededShuffle(baseFiltered);
    } else {
      filtered = sortByCollectionReverse(baseFiltered);
    }
    filtered = clusterTallPairs(filtered);
    galleryPhotos = filtered;
    renderGallery(filtered);
    observeGallery();
    updateSeriesNote(filter);
  });

  window.addEventListener('popstate', () => {
    const filter = getCollectionFromPath();
    const btn = filtersContainer.querySelector(`[data-filter="${filter}"]`);
    if (btn) btn.click();
  });

  // Intercept in-page anchor nav so <base href="../"> doesn't break them
  document.querySelectorAll('.nav a[href^="#"], .mobile-nav a[href^="#"]').forEach(link => {
    link.addEventListener('click', (e) => {
      const targetId = link.getAttribute('href').slice(1);
      const target = targetId ? document.getElementById(targetId) : null;
      if (target) {
        e.preventDefault();
        target.scrollIntoView({ behavior: 'smooth' });
      }
    });
  });

  // Photography (desktop nav) → dropdown of collections right below the link
  const photoLink = document.querySelector('.nav a[href="#work"]');
  if (photoLink) {
    const navItem = photoLink.parentElement;
    navItem.classList.add('nav__item--dropdown');

    const navDropdown = document.createElement('div');
    navDropdown.className = 'nav__dropdown filters__panel';
    // Clone the in-page panel's own children so the two menus can't drift apart —
    // same modes row, same month-grouped cover grid. Children, not the element
    // itself, because that carries id="filters-menu" and ids must stay unique.
    // Clicks delegate back to the original buttons, so the filtering logic has
    // exactly one implementation.
    const sourceMenu = document.getElementById('filters-menu');
    if (sourceMenu) {
      [...sourceMenu.children].forEach(child => navDropdown.appendChild(child.cloneNode(true)));
    }
    navDropdown.addEventListener('click', (e) => {
      const clicked = e.target.closest('.filters__btn');
      if (!clicked) return;
      e.stopPropagation();
      const original = filtersContainer.querySelector(
        `.filters__btn[data-filter="${clicked.dataset.filter}"]`);
      if (original) original.click();
      navDropdown.classList.remove('nav__dropdown--open');
      photoLink.setAttribute('aria-expanded', 'false');
      document.getElementById('work').scrollIntoView({ behavior: 'smooth' });
    });
    navItem.appendChild(navDropdown);

    photoLink.setAttribute('aria-expanded', 'false');
    // Replace the anchor's own click behavior with the dropdown toggle
    photoLink.addEventListener('click', (e) => {
      e.preventDefault();
      e.stopPropagation();
      const isOpen = navDropdown.classList.toggle('nav__dropdown--open');
      photoLink.setAttribute('aria-expanded', String(isOpen));
    }, true);

    document.addEventListener('click', (e) => {
      if (!navItem.contains(e.target)) {
        navDropdown.classList.remove('nav__dropdown--open');
        photoLink.setAttribute('aria-expanded', 'false');
      }
    });
  }

  // Filters dropdown toggle
  const filtersToggle = document.getElementById('filters-toggle');
  const filtersMenu = document.getElementById('filters-menu');
  if (filtersToggle && filtersMenu) {
    filtersToggle.addEventListener('click', (e) => {
      e.stopPropagation();
      const isOpen = filtersMenu.classList.toggle('filters__menu--open');
      filtersToggle.setAttribute('aria-expanded', isOpen);
    });
    document.addEventListener('click', (e) => {
      if (!filtersContainer.contains(e.target)) {
        filtersMenu.classList.remove('filters__menu--open');
        filtersToggle.setAttribute('aria-expanded', 'false');
      }
    });
  }

  // Nav scroll
  function updateNav() {
    const heroBottom = hero.getBoundingClientRect().bottom;
    const pastHero = heroBottom <= 0;
    nav.classList.toggle('nav--hero', !pastHero);
    nav.classList.toggle('nav--scrolled', pastHero);
  }

  window.addEventListener('scroll', updateNav, { passive: true });
  updateNav();

  // Lightbox
  function openLightbox(index) {
    currentLightboxIndex = index;
    const photo = galleryPhotos[index];
    if (!photo) return;

    lightboxImg.src = photo.fileXl || photo.fileFull || photo.file;
    lightboxImg.alt = photo.title;
    lightboxTitle.textContent = photo.title;

    const details = [photo.location, photo.date, photo.camera]
      .filter(Boolean).join('  ·  ');
    lightboxDetails.textContent = details;

    const liked = getLiked();
    lightboxLikeBtn.classList.toggle('lightbox__like--liked', !!liked[photo.id]);
    lightboxLikeBtn.dataset.photoId = photo.id;

    fetchLikeCount(photo.id).then(count => {
      lightboxLikeCount.textContent = count || '';
    });

    lightbox.classList.add('lightbox--open');
    document.body.style.overflow = 'hidden';
  }

  function closeLightbox() {
    lightbox.classList.remove('lightbox--open');
    document.body.style.overflow = '';
    currentLightboxIndex = -1;
  }

  function navigateLightbox(dir) {
    const newIndex = currentLightboxIndex + dir;
    if (newIndex < 0 || newIndex >= galleryPhotos.length) return;
    openLightbox(newIndex);
  }

  lightboxLikeBtn.addEventListener('click', async () => {
    const photoId = lightboxLikeBtn.dataset.photoId;
    const count = await toggleLike(photoId);
    lightboxLikeBtn.classList.add('lightbox__like--liked');
    lightboxLikeCount.textContent = count || '';

    const galleryCountEl = document.querySelector(`[data-count-id="${photoId}"]`);
    if (galleryCountEl) galleryCountEl.textContent = count || '';
    const galleryLikeBtn = document.querySelector(`.gallery__like[data-photo-id="${photoId}"]`);
    if (galleryLikeBtn) galleryLikeBtn.classList.add('gallery__like--liked');
  });

  document.querySelector('.lightbox__close').addEventListener('click', closeLightbox);
  document.querySelector('.lightbox__nav--prev').addEventListener('click', () => navigateLightbox(-1));
  document.querySelector('.lightbox__nav--next').addEventListener('click', () => navigateLightbox(1));

  lightbox.addEventListener('click', (e) => {
    if (e.target === lightbox) closeLightbox();
  });

  document.addEventListener('keydown', (e) => {
    if (!lightbox.classList.contains('lightbox--open')) return;
    if (e.key === 'Escape') closeLightbox();
    if (e.key === 'ArrowLeft') navigateLightbox(-1);
    if (e.key === 'ArrowRight') navigateLightbox(1);
  });

  // Mobile nav
  hamburger.addEventListener('click', () => {
    mobileNav.classList.toggle('mobile-nav--open');
  });
  mobileNav.querySelectorAll('a').forEach(link => {
    link.addEventListener('click', () => mobileNav.classList.remove('mobile-nav--open'));
  });

  // ─── Notes / Guestbook ───

  const collectionDisplayNames = (function () {
    const base = { 'all': 'All (Ordered)', 'shuffled': 'All (Shuffled)', 'favorites': "Ben's Favorites" };
    (window.SITE_CONFIG?.collections || []).forEach(c => { base[c.id] = c.displayName; });
    (window.SITE_CONFIG?.series || []).forEach(s => { base[s.id] = s.label; });
    return base;
  })();

  function renderNote(data) {
    const note = document.createElement('div');
    note.className = 'notes__item';

    const date = data.timestamp
      ? new Date(data.timestamp).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })
      : '';

    const noteCol = data.collection || 'highway-1';
    const colLabel = collectionDisplayNames[noteCol] || noteCol;

    const nameHtml = data.name
      ? `<span class="notes__author">${escapeHtml(data.name)}</span>`
      : `<span class="notes__author notes__author--anon">Anonymous</span>`;

    note.innerHTML = `
      <div class="notes__item-header">
        <span class="notes__byline">
          ${nameHtml}
          <span class="notes__sep">|</span>
          <button class="notes__collection-link" data-filter="${noteCol}">${colLabel}</button>
        </span>
        <span class="notes__date">${date}</span>
      </div>
      <p class="notes__message">${escapeHtml(data.message)}</p>
    `;
    return note;
  }

  function escapeHtml(str) {
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
  }

  // Click on a collection link in a note → switch filter and scroll to gallery
  notesList.addEventListener('click', (e) => {
    if (!e.target.matches('.notes__collection-link')) return;
    const filter = e.target.dataset.filter;
    const btn = filtersContainer.querySelector(`[data-filter="${filter}"]`);
    if (btn) {
      btn.click();
      document.getElementById('work').scrollIntoView({ behavior: 'smooth' });
    }
  });

  let notesUnsubscribe = null;

  function loadNotes() {
    if (notesUnsubscribe) notesUnsubscribe();

    if (firebaseReady) {
      const q = query(collection(db, 'notes'), orderBy('timestamp', 'desc'), limit(50));
      notesUnsubscribe = onSnapshot(q, (snapshot) => {
        notesList.innerHTML = '';
        if (snapshot.empty) {
          notesList.innerHTML = '<p class="notes__empty">No notes yet. Be the first.</p>';
          return;
        }
        snapshot.forEach(doc => notesList.appendChild(renderNote(doc.data())));
      });
    } else {
      const localNotes = JSON.parse(localStorage.getItem('notes') || '[]');
      notesList.innerHTML = '';
      if (localNotes.length === 0) {
        notesList.innerHTML = '<p class="notes__empty">No notes yet. Be the first.</p>';
      } else {
        localNotes.forEach(n => notesList.appendChild(renderNote(n)));
      }
    }
  }

  loadNotes();

  notesForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const nameInput = notesForm.querySelector('.notes__input--name');
    const messageInput = notesForm.querySelector('.notes__input--message');
    const message = messageInput.value.trim();
    if (!message) return;

    const noteData = {
      name: nameInput.value.trim() || '',
      message,
      timestamp: Date.now(),
      collection: activeCollection
    };

    const submitBtn = notesForm.querySelector('.notes__submit');
    submitBtn.disabled = true;
    submitBtn.textContent = '...';

    if (firebaseReady) {
      try {
        await addDoc(collection(db, 'notes'), noteData);
      } catch { /* fail silently */ }
    } else {
      const localNotes = JSON.parse(localStorage.getItem('notes') || '[]');
      localNotes.unshift(noteData);
      localStorage.setItem('notes', JSON.stringify(localNotes));
      notesList.innerHTML = '';
      localNotes.forEach(n => notesList.appendChild(renderNote(n)));
    }

    nameInput.value = '';
    messageInput.value = '';
    submitBtn.disabled = false;
    submitBtn.textContent = 'Post';
  });

  // Earth tones: terracotta, olive, slate, ochre, teal, umber, clay, moss.
  const PIN_COLORS = ['#b5603c', '#6b7d3f', '#5a7a8c', '#c49a3a', '#3d5e5a', '#7a5537', '#9c6b7a', '#8a9a5b'];

  // Map pins — group collections that share coordinates (e.g. all Boulder-area shoots).
  const mapLocations = (function () {
    const byPlace = new Map();
    (window.SITE_CONFIG?.collections || []).forEach(c => {
      const key = `${c.coords[0].toFixed(3)},${c.coords[1].toFixed(3)}`;
      if (!byPlace.has(key)) {
        byPlace.set(key, { lat: c.coords[0], lng: c.coords[1], label: c.placeLabel, collections: [] });
      }
      byPlace.get(key).collections.push(c.id);
    });
    const locs = Array.from(byPlace.values());

    // Colour by spacing, not by category: each pin takes whichever palette colour is
    // furthest from any pin already wearing it, so neighbours in a cluster differ.
    // Walked in config order (oldest first), so adding a collection never recolours
    // existing pins.
    const dist = (a, b) => Math.hypot(a.lat - b.lat,
      (a.lng - b.lng) * Math.cos((a.lat + b.lat) / 2 * Math.PI / 180));
    locs.forEach((loc, i) => {
      let best = 0, bestGap = -1;
      PIN_COLORS.forEach((color, ci) => {
        const gap = Math.min(Infinity, ...locs.slice(0, i).filter(o => o.color === ci).map(o => dist(o, loc)));
        if (gap > bestGap) { bestGap = gap; best = ci; }
      });
      loc.color = best;
    });
    return locs;
  })();

  const collectionLabels = (function () {
    const out = {};
    (window.SITE_CONFIG?.collections || []).forEach(c => {
      out[c.id] = `${c.dateLabel} — ${c.placeLabel}`;
    });
    return out;
  })();

  function navigateToCollection(filter) {
    const btn = filtersContainer.querySelector(`[data-filter="${filter}"]`);
    if (btn) {
      btn.click();
      document.getElementById('work').scrollIntoView({ behavior: 'smooth' });
    }
  }

  function getCollectionPreview(collection) {
    const p = photos.find(ph => ph.collection === collection && !ph.hero);
    return p ? p.file : null;
  }

  function initMap() {
    const mapEl = document.getElementById('map');
    if (!mapEl || typeof L === 'undefined') return;

    const map = L.map(mapEl, {
      center: [40, -105],
      zoom: 3,
      scrollWheelZoom: false,
      zoomControl: true,
      attributionControl: true,
    });

    // Esri World Light Gray Base — no API key required, light gray, unlabeled.
    // CARTO's free basemap tier was discontinued; anon requests now get watermarked.
    L.tileLayer('https://services.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}', {
      attribution: '&copy; Esri',
      maxZoom: 16,
    }).addTo(map);

    const bounds = L.latLngBounds(mapLocations.map(l => [l.lat, l.lng]));

    mapLocations.forEach(loc => {
      const icon = L.divIcon({
        className: '',
        html: `<div class="map__pin" style="background:${PIN_COLORS[loc.color]}"></div>`,
        iconSize: [14, 14],
        iconAnchor: [7, 7],
      });
      const marker = L.marker([loc.lat, loc.lng], { icon }).addTo(map);

      const collections = loc.collections;

      if (collections.length === 1) {
        const collection = collections[0];
        const preview = getCollectionPreview(collection);
        const popupHtml = `
          <div class="map-popup">
            <div class="map-popup__title">${loc.label}</div>
            ${preview ? `<img class="map-popup__img" src="${preview}" alt="" />` : ''}
            <button class="map-popup__item" data-collection="${collection}">${collectionLabels[collection] || collection}</button>
          </div>
        `;
        marker.bindPopup(popupHtml, { closeButton: true, minWidth: 200 });
      } else {
        const items = collections
          .map(c => `<button class="map-popup__item" data-collection="${c}">${collectionLabels[c] || c}</button>`)
          .join('');
        marker.bindPopup(`
          <div class="map-popup">
            <div class="map-popup__title">${loc.label}</div>
            <div class="map-popup__list">${items}</div>
          </div>
        `, { closeButton: true, minWidth: 220 });
      }
    });

    // Been there, no photos here yet: a small grey dot, always underneath the photo pins.
    (window.SITE_CONFIG?.places || []).forEach(([name, lat, lng, what]) => {
      const icon = L.divIcon({ className: '', html: '<div class="map__dot"></div>', iconSize: [16, 16], iconAnchor: [8, 8] });
      L.marker([lat, lng], { icon, alt: name, zIndexOffset: -10000 }).addTo(map).bindPopup(`
        <div class="map-popup map-popup--dot">
          <div class="map-popup__title">${name.replace('&', '&amp;')}</div>
          <p>${what ? what + '. ' : ''}No photos here yet</p>
        </div>
      `, { closeButton: true, minWidth: 160 });
    });

    map.on('popupopen', (e) => {
      const popupEl = e.popup.getElement();
      popupEl.querySelectorAll('.map-popup__item').forEach(btn => {
        btn.addEventListener('click', () => {
          const collection = btn.dataset.collection;
          map.closePopup();
          navigateToCollection(collection);
        });
      });
    });

    map.fitBounds(bounds, { padding: [30, 30], maxZoom: 5 });
  }
});
