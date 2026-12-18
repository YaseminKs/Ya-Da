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


/* ---------- Bag + wishlist ---------- */

const cartCount = document.getElementById('cartCount');
const cartBtn = document.getElementById('cartBtn');
const toast = document.getElementById('toast');

const BAG_KEY = 'yada-bag';
const SESSION_KEY = 'yada-session';

let toastTimer;
let cartBusy = false;

function showToast(msg) {
  toast.textContent = msg;
  toast.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(
    () => toast.classList.remove('show'), 2600
  );
}

function getCartToken() {
  return sessionStorage.getItem(SESSION_KEY)
    || localStorage.getItem(SESSION_KEY);
}

/* ---------- Wishlist storage ---------- */

function saveBag() {
  sessionStorage.setItem(
    BAG_KEY,
    JSON.stringify({ wishlist: [...wishlist] })
  );
}

function restoreWishlist() {
  try {
    const saved = JSON.parse(
      sessionStorage.getItem(BAG_KEY)
    );

    wishlist.clear();

    if (Array.isArray(saved?.wishlist)) {
      saved.wishlist.forEach(name => wishlist.add(name));
    }

    document.querySelectorAll('.wish-btn').forEach(btn => {
      const title = btn.closest('.product-card')
        ?.querySelector('.pc-title');

      if (title) {
        btn.setAttribute(
          'aria-pressed',
          String(wishlist.has(title.textContent))
        );
      }
    });

    saveBag();
  } catch {
    sessionStorage.removeItem(BAG_KEY);
  }
}

/* ---------- Cart dialog ---------- */

const cartDialog = document.createElement('dialog');

cartDialog.className = 'cart-dialog';
cartDialog.setAttribute('aria-labelledby', 'cartTitle');

cartDialog.innerHTML = `
  <div class="cart-dialog-header">
    <h2 id="cartTitle">Your shopping bag</h2>
    <button type="button" class="btn btn-soft"
      id="closeCart">Close</button>
  </div>
  <p id="cartStatus" role="status"></p>
  <div id="cartList"></div>
  <div class="cart-total" id="cartTotal"></div>
`;

document.body.appendChild(cartDialog);

const cartList = document.getElementById('cartList');
const cartTotal = document.getElementById('cartTotal');
const cartStatus = document.getElementById('cartStatus');

document.getElementById('closeCart')
  .addEventListener('click', () => cartDialog.close());

function formatCartPrice(cents) {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD'
  }).format(cents / 100);
}

function showBag() {
  cartCount.textContent = `(${cartItems})`;

  cartBtn.setAttribute(
    'aria-label',
    `Shopping bag, ${cartItems} item${cartItems === 1 ? '' : 's'}`
  );
}

function clearCartView() {
  cartItems = 0;
  showBag();
  cartList.replaceChildren();
  cartTotal.textContent = '';
  cartStatus.textContent = '';
}

function renderCart(data) {
  cartItems = data.total_quantity;
  showBag();

  cartList.replaceChildren();
  cartStatus.textContent = '';

  if (data.items.length === 0) {
    cartStatus.textContent = 'Your bag is empty.';
  }

  data.items.forEach(item => {
    const row = document.createElement('div');
    row.className = 'cart-item';

    const details = document.createElement('div');

    const title = document.createElement('strong');
    title.textContent = item.title;

    const quantity = document.createElement('p');
    quantity.textContent =
      `Quantity: ${item.quantity} | ${formatCartPrice(item.price_cents)} each`;

    const subtotal = document.createElement('p');
    subtotal.textContent =
      formatCartPrice(item.subtotal_cents);

    const remove = document.createElement('button');
    remove.type = 'button';
    remove.className = 'btn btn-soft';
    remove.textContent = 'Remove';

    remove.addEventListener('click', () => {
      removeCartItem(item.product_id);
    });

    details.append(title, quantity, subtotal);
    row.append(details, remove);
    cartList.appendChild(row);
  });

  cartTotal.textContent =
    `Total: ${formatCartPrice(data.total_cents)}`;
}

/* ---------- Authenticated Cart API ---------- */

async function cartRequest(path, method = 'GET', body) {
  const token = getCartToken();

  if (!token) {
    clearCartView();
    throw new Error('Please sign in to use your bag.');
  }

  const headers = {
    Authorization: `Bearer ${token}`
  };

  const options = {
    method,
    headers,
    cache: 'no-store'
  };

  if (body !== undefined) {
    headers['Content-Type'] = 'application/json';
    options.body = JSON.stringify(body);
  }

  const response = await fetch(path, options);

  if (token !== getCartToken()) {
    clearCartView();
    throw new Error('Your session has changed.');
  }

  if (response.status === 401) {
    sessionStorage.removeItem(SESSION_KEY);
    localStorage.removeItem(SESSION_KEY);

    clearCartView();

    throw new Error(
      'Your session has expired. Please sign in again.'
    );
  }

  if (!response.ok) {
    throw new Error(
      `Unable to update your bag (HTTP ${response.status}).`
    );
  }

  const data = await response.json();

  if (token !== getCartToken()) {
    clearCartView();
    throw new Error('Your session has changed.');
  }

  return data;
}

/* ---------- Load cart ---------- */

async function loadCart() {
  if (cartBusy) return;

  if (!getCartToken()) {
    clearCartView();
    cartStatus.textContent = 'Please sign in to view your bag.';
    return;
  }

  cartBusy = true;

  try {
    const data = await cartRequest('/api/cart');
    renderCart(data);
  } catch (error) {
    clearCartView();
    cartStatus.textContent = error.message;
  } finally {
    cartBusy = false;
  }
}

/* ---------- Resolve home-page product IDs ---------- */

async function resolveProductId(button) {
  const id = Number(button.dataset.productId);

  if (Number.isSafeInteger(id) && id > 0) {
    return id;
  }

  const image = button.closest('.product-card')
    ?.querySelector('.pc-media img');

  const imagePath = image?.getAttribute('src');

  const response = await fetch('/api/products');

  if (!response.ok) {
    throw new Error('Unable to load products.');
  }

  const products = await response.json();

  const product = products.find(
    p => p.image_path === imagePath
  );

  if (!product) {
    throw new Error('Product not found.');
  }

  return product.id;
}

/* ---------- Add product ---------- */

async function addCartItem(button) {
  if (cartBusy) return;

  if (!getCartToken()) {
    clearCartView();
    showToast('Please sign in to add products.');
    window.location.href = 'login.html';
    return;
  }

  cartBusy = true;
  button.disabled = true;

  const originalToken = getCartToken();

  try {
    const productId = await resolveProductId(button);

    if (originalToken !== getCartToken()) {
      throw new Error('Your session has changed.');
    }

    const data = await cartRequest(
      '/api/cart/items',
      'POST',
      {
        product_id: productId,
        quantity: 1
      }
    );

    renderCart(data);

    cartCount.classList.remove('bump');
    void cartCount.offsetWidth;
    cartCount.classList.add('bump');

    showToast(`${button.dataset.name} added to your bag`);

  } catch (error) {
    showToast(error.message);
  } finally {
    button.disabled = false;
    cartBusy = false;
  }
}

/* ---------- Remove product ---------- */

async function removeCartItem(productId) {
  if (cartBusy) return;

  cartBusy = true;

  try {
    const data = await cartRequest(
      `/api/cart/items/${productId}`,
      'DELETE'
    );

    renderCart(data);
    showToast('Product removed from your bag.');

  } catch (error) {
    cartStatus.textContent = error.message;
  } finally {
    cartBusy = false;
  }
}

/* ---------- Event delegation ---------- */

cartBtn.addEventListener('click', () => {
  if (!getCartToken()) {
    clearCartView();
    window.location.href = 'login.html';
    return;
  }

  if (!cartDialog.open) {
    cartDialog.showModal();
  }

  loadCart();
});

document.addEventListener('click', e => {
  const add = e.target.closest('.add-to-bag');

  if (add) {
    addCartItem(add);
    return;
  }

  const wish = e.target.closest('.wish-btn');

  if (wish) {
    const name = wish.closest('.product-card')
      .querySelector('.pc-title').textContent;

    const saved =
      wish.getAttribute('aria-pressed') !== 'true';

    wish.setAttribute('aria-pressed', String(saved));

    saved ? wishlist.add(name) : wishlist.delete(name);

    saveBag();

    showToast(
      saved ? `${name} saved` : `${name} removed from saved`
    );
  }
});

restoreWishlist();
loadCart();

addEventListener('pageshow', e => {
  if (e.persisted) {
    clearCartView();
    restoreWishlist();
    loadCart();
  }
});

addEventListener('storage', e => {
  if (e.key === SESSION_KEY || e.key === null) {
    clearCartView();
    cartDialog.close();
    loadCart();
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
