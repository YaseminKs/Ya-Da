/* =========================================================
   ya da — main page interactions
   Also loaded by products.html for the bag, wishlist, menu and newsletter.
   ========================================================= */
document.documentElement.classList.add('js');

/* ---------- Comparative sets data ----------
   Add a new pair here and a matching tab in index.html to grow the switcher. */
const SETS = [
  {
    alpha: {
      title: 'The Structured Camel Coat',
      price: '$520 USD',
      image: 'assets/products/clothing/camel-wool-coat.webp',
      alt: 'Camel belted wool coat',
      w: 800, h: 1200,
      material: '100% recycled wool',
      desc: 'Clean architectural lines, a dropped shoulder and a self-tie belt. Made for brisk mornings and long walks.',
      silhouette: 'Architectural belted cut',
      provenance: 'Prato, Italy'
    },
    beta: {
      title: 'The Fluid Cable Cardigan',
      price: '$265 USD',
      image: 'assets/products/clothing/cream-knit-cardigan.webp',
      alt: 'Cream cable-knit cardigan with wooden buttons',
      w: 1200, h: 1200,
      material: 'Organic undyed wool',
      desc: 'A soft, relaxed cardigan with deep cables and natural wooden buttons. Easy to layer, warm without weight.',
      silhouette: 'Relaxed cocoon drape',
      provenance: 'Bursa, Türkiye'
    }
  },
  {
    alpha: {
      title: 'The Monolith Vase',
      price: '$95 USD',
      image: 'assets/products/home/ceramic-flower-vase.webp',
      alt: 'Rounded cream ceramic vase holding baby’s breath',
      w: 1097, h: 1200,
      material: 'Matte stoneware',
      desc: 'A rounded, weighty vessel with a soft matte finish. Holds a single branch or a full bunch with the same calm.',
      silhouette: 'Rounded monolith',
      provenance: 'Avanos, Cappadocia'
    },
    beta: {
      title: 'The Ribbed Amber Candle',
      price: '$48 USD',
      image: 'assets/products/home/warm-ribbed-candle-still-life.webp',
      alt: 'Two lit candles in ribbed amber and clear glass jars',
      w: 1200, h: 800,
      material: 'Soy & beeswax blend',
      desc: 'Hand-poured into ribbed glass that throws warm light across the room. Burns slowly for around fifty hours.',
      silhouette: 'Ribbed glass vessel',
      provenance: 'İzmir, Türkiye'
    }
  }
];

const BAG_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 8h14l-1 12H6Z"/><path d="M9 8V6.5a3 3 0 0 1 6 0V8"/></svg>';
const HEART_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 19.5s-7-4.3-7-9.3A3.9 3.9 0 0 1 12 8a3.9 3.9 0 0 1 7 2.2c0 5-7 9.3-7 9.3Z"/></svg>';

const wishlist = new Set();
let cartItems = 0;

function escapeHTML(str) {
  return String(str).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

function cardHTML(p, side) {
  const isAlpha = side === 'alpha';
  const t = escapeHTML(p.title);
  return `
    <article class="product-card" data-side="${side}">
      <header class="pc-top">
        <span class="badge ${isAlpha ? 'badge-alpha' : 'badge-beta'}">Selection ${isAlpha ? 'Alpha' : 'Beta'}</span>
        <span class="pc-price">${escapeHTML(p.price)}</span>
      </header>
      <div class="pc-media">
        <img src="${p.image}" alt="${escapeHTML(p.alt)}" width="${p.w}" height="${p.h}">
        <span class="material-chip">${escapeHTML(p.material)}</span>
      </div>
      <h3 class="pc-title">${t}</h3>
      <p class="pc-desc">${escapeHTML(p.desc)}</p>
      <dl class="pc-specs">
        <div><dt>Silhouette</dt><dd>${escapeHTML(p.silhouette)}</dd></div>
        <div><dt>Provenance</dt><dd>${escapeHTML(p.provenance)}</dd></div>
      </dl>
      <div class="pc-actions">
        <button class="btn ${isAlpha ? 'btn-primary' : 'btn-olive'} btn-block add-to-bag" data-name="${t}">${BAG_ICON}Acquire ${isAlpha ? 'Alpha' : 'Beta'}</button>
        <button class="wish-btn" aria-label="Save ${t}" aria-pressed="${wishlist.has(p.title)}">${HEART_ICON}</button>
      </div>
    </article>`;
}

/* ---------- Duality switcher (main page only) ---------- */
const grid = document.getElementById('compareGrid');
const tabs = document.querySelectorAll('.switch-tab');
const counter = document.getElementById('setCounter');
let currentSet = 0;

function showSet(index) {
  if (index === currentSet) return;
  currentSet = index;
  tabs.forEach((tab, i) => {
    const active = i === index;
    tab.classList.toggle('is-active', active);
    tab.setAttribute('aria-selected', active);
  });
  counter.textContent = `Set ${String(index + 1).padStart(2, '0')} of ${String(SETS.length).padStart(2, '0')}`;

  // preload, fade out, swap, fade in
  const set = SETS[index];
  [set.alpha.image, set.beta.image].forEach(src => { const i = new Image(); i.src = src; });
  grid.classList.add('is-switching');
  setTimeout(() => {
    grid.innerHTML = cardHTML(set.alpha, 'alpha') + cardHTML(set.beta, 'beta');
    grid.scrollLeft = 0;
    grid.classList.remove('is-switching');
  }, 280);
}

if (grid) {
  tabs.forEach((tab, i) => tab.addEventListener('click', () => showSet(i)));
  // arrow keys move between tabs
  document.querySelector('.duality-switch').addEventListener('keydown', e => {
    if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
    const next = (currentSet + (e.key === 'ArrowRight' ? 1 : -1) + SETS.length) % SETS.length;
    showSet(next);
    tabs[next].focus();
  });
}

/* ---------- Bag + wishlist (event delegation, works after re-render) ---------- */
const cartCount = document.getElementById('cartCount');
const cartBtn = document.getElementById('cartBtn');
const toast = document.getElementById('toast');
let toastTimer;

function showToast(msg) {
  toast.textContent = msg;
  toast.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove('show'), 2600);
}

// Kept while the tab is open, so the main page and the products page show the same bag.
const BAG_KEY = 'yada-bag';

function saveBag() {
  sessionStorage.setItem(BAG_KEY, JSON.stringify({ items: cartItems, wishlist: [...wishlist] }));
}
function showBag() {
  cartCount.textContent = `(${cartItems})`;
  cartBtn.setAttribute('aria-label', `Shopping bag, ${cartItems} item${cartItems === 1 ? '' : 's'}`);
}
function restoreBag() {
  const saved = JSON.parse(sessionStorage.getItem(BAG_KEY));
  if (!saved) return;
  cartItems = saved.items;
  wishlist.clear();
  saved.wishlist.forEach(name => wishlist.add(name));
  showBag();
  document.querySelectorAll('.wish-btn').forEach(btn => {
    btn.setAttribute('aria-pressed', wishlist.has(btn.closest('.product-card').querySelector('.pc-title').textContent));
  });
}
restoreBag();
// the Back button can bring back an old copy of the page
addEventListener('pageshow', e => { if (e.persisted) restoreBag(); });

document.addEventListener('click', e => {
  const add = e.target.closest('.add-to-bag');
  if (add) {
    cartItems += 1;
    saveBag();
    showBag();
    cartCount.classList.remove('bump'); void cartCount.offsetWidth; cartCount.classList.add('bump');
    showToast(`${add.dataset.name} added to your bag`);
    return;
  }
  const wish = e.target.closest('.wish-btn');
  if (wish) {
    const name = wish.closest('.product-card').querySelector('.pc-title').textContent;
    const saved = wish.getAttribute('aria-pressed') !== 'true';
    wish.setAttribute('aria-pressed', saved);
    saved ? wishlist.add(name) : wishlist.delete(name);
    saveBag();
    showToast(saved ? `${name} saved` : `${name} removed from saved`);
  }
});

/* ---------- Mobile menu ---------- */
const menuToggle = document.getElementById('menuToggle');
const mobileMenu = document.getElementById('mobileMenu');

function setMenu(open) {
  menuToggle.setAttribute('aria-expanded', open);
  menuToggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
  mobileMenu.hidden = !open;
}
menuToggle.addEventListener('click', () => setMenu(menuToggle.getAttribute('aria-expanded') !== 'true'));
mobileMenu.addEventListener('click', e => { if (e.target.closest('a')) setMenu(false); });
document.addEventListener('keydown', e => { if (e.key === 'Escape') setMenu(false); });

/* ---------- Newsletter ---------- */
const form = document.getElementById('newsletter');
const msg = document.getElementById('formMsg');
form.addEventListener('submit', e => {
  e.preventDefault();
  const email = form.email.value.trim();
  const valid = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
  msg.className = 'form-msg ' + (valid ? 'ok' : 'error');
  msg.textContent = valid ? 'Thank you. The next dispatch is on its way to you.' : 'Please enter a valid email address.';
  if (valid) form.reset();
});

/* ---------- Reveal on scroll ---------- */
const revealEls = document.querySelectorAll('.reveal');
if ('IntersectionObserver' in window) {
  const io = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) { entry.target.classList.add('is-visible'); io.unobserve(entry.target); }
    });
  }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
  revealEls.forEach(el => io.observe(el));
} else {
  revealEls.forEach(el => el.classList.add('is-visible'));
}

/* ---------- Footer year ---------- */
document.getElementById('year').textContent = new Date().getFullYear();
