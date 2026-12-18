/* =========================================================
   ya da — all products page (products.html)
   Loaded after main.js, which handles the bag, the wishlist,
   the menu and the newsletter on both pages.
   ========================================================= */

/* ---------- Product list ----------
   To add a product, put its photo in assets/products/<category>/ and add a line here.
   crop: 'top' keeps the top of a tall photo visible in the card.
   price is in US dollars. "draft price" marks prices that still have to be confirmed.
   Products that are also on the main page must keep the same title and price there
   (index.html and SETS in main.js). */
const PRODUCT_METADATA = [
  // clothing
  { title: 'The Structured Camel Coat', price: 520, category: 'clothing', image: 'assets/products/clothing/camel-wool-coat.webp', w: 800, h: 1200, alt: 'Camel belted wool coat', meta: '100% recycled wool', crop: 'top' },
  { title: 'The Burgundy Belted Coat', price: 480, category: 'clothing', image: 'assets/products/clothing/burgundy-wool-coat-elegance.webp', w: 900, h: 1200, alt: 'Burgundy belted wool coat with gathered cuffs, worn over a cream turtleneck', meta: 'Brushed wool, tonal buttons' },
  { title: 'The Burgundy Studio Coat', price: 495, category: 'clothing', image: 'assets/products/clothing/burgundy-coat-in-minimal-studio.webp', w: 900, h: 1200, alt: 'Long burgundy coat with a tie belt and buttoned cuff straps', meta: 'Long line, wide lapels', crop: 'top' }, // draft price
  { title: 'The Tailored Beige Blazer', price: 320, category: 'clothing', image: 'assets/products/clothing/tailored-beige-blazer.webp', w: 900, h: 1200, alt: 'Beige single-button blazer with flap pockets', meta: 'Single button, flap pockets' }, // draft price
  { title: 'The Fluid Cable Cardigan', price: 265, category: 'clothing', image: 'assets/products/clothing/cream-knit-cardigan.webp', w: 1200, h: 1200, alt: 'Cream cable-knit cardigan with wooden buttons', meta: 'Organic undyed wool' },
  { title: 'The Raw Cable Knit', price: 220, category: 'clothing', image: 'assets/products/clothing/cream-cable-knit-sweater.webp', w: 1097, h: 1200, alt: 'Cream cable-knit wool sweater laid flat', meta: 'Undyed wool, hand-finished' },
  { title: 'The Chocolate Turtleneck', price: 195, category: 'clothing', image: 'assets/products/clothing/chocolate-turtleneck-sweater.webp', w: 1200, h: 1200, alt: 'Chocolate brown ribbed turtleneck sweater', meta: 'Ribbed knit, relaxed fit' }, // draft price
  { title: 'The Ivory Wide-Leg Trousers', price: 175, category: 'clothing', image: 'assets/products/clothing/ivory-wide-leg-trousers.webp', w: 900, h: 1200, alt: 'Ivory high-waisted trousers with wide pleated legs', meta: 'High waist, pressed pleats' }, // draft price
  { title: 'The Satin Peplum Blouse', price: 165, category: 'clothing', image: 'assets/products/clothing/burgundy-satin-peplum-blouse-display.webp', w: 900, h: 1200, alt: 'Burgundy satin blouse with a tie waist and gold buttons', meta: 'Burgundy satin, tie waist' }, // draft price
  { title: 'The Classic White Shirt', price: 120, category: 'clothing', image: 'assets/products/clothing/classic-white-shirt.webp', w: 1200, h: 1200, alt: 'White button-up shirt on a wooden hanger', meta: 'Open collar, curved hem' }, // draft price

  // accessories
  { title: 'Classic Leather Handbag', price: 59, category: 'accessories', image: 'assets/products/accessories/classic-leather-handbag-advertisement.webp', w: 900, h: 1200, alt: 'Dark brown leather handbag with a gold clasp and shoulder strap', meta: 'Dark brown leather, gold clasp' }, // price is printed on the photo
  { title: 'The Cognac Leather Bag', price: 95, category: 'accessories', image: 'assets/products/accessories/cognac-leather-bag.webp', w: 1200, h: 1200, alt: 'Cognac leather top-handle bag with a square gold buckle', meta: 'Cognac leather, square buckle' }, // draft price
  { title: 'The Ivory Scarf Handbag', price: 110, category: 'accessories', image: 'assets/products/accessories/elegant-ivory-handbag-with-silk-scarf.webp', w: 900, h: 1200, alt: 'Ivory handbag with a floral silk scarf tied to the handle', meta: 'Ivory leather, silk scarf' }, // draft price
  { title: 'The Cream Leather Loafers', price: 155, category: 'accessories', image: 'assets/products/accessories/cream-leather-loafers.webp', w: 1200, h: 1200, alt: 'Pair of cream leather loafers with gold horsebit buckles', meta: 'Cream leather, gold hardware' }, // draft price
  { title: 'The Beige Cashmere Scarf', price: 140, category: 'accessories', image: 'assets/products/accessories/beige-cashmere-scarf.webp', w: 1097, h: 1200, alt: 'Beige cashmere scarf with long fringes', meta: 'Cashmere, fringed ends' }, // draft price
  { title: 'The Botanical Silk Scarf', price: 115, category: 'accessories', image: 'assets/products/accessories/botanical-burgundy-silk-scarf-still-life.webp', w: 1097, h: 1200, alt: 'Cream silk scarf with burgundy flowers and a burgundy border', meta: 'Printed silk, burgundy border' }, // draft price

  // home
  { title: 'The Monolith Vase', price: 95, category: 'home', image: 'assets/products/home/ceramic-flower-vase.webp', w: 1097, h: 1200, alt: 'Rounded cream ceramic vase holding baby’s breath', meta: 'Matte stoneware' },
  { title: 'The Spiral Blossom Vase', price: 78, category: 'home', image: 'assets/products/home/ivory-blossom-vase-still-life.webp', w: 1097, h: 1200, alt: 'Glossy ivory vase with spiral ridges holding blossom branches', meta: 'Glazed ceramic, spiral relief' }, // draft price
  { title: 'The Gold Hourglass', price: 85, category: 'home', image: 'assets/products/home/elegant-gold-hourglass-still-life.webp', w: 1097, h: 1200, alt: 'Gold-framed hourglass on a white marble base', meta: 'Gold frame, marble base' }, // draft price
  { title: 'The Ribbed Amber Candle', price: 48, category: 'home', image: 'assets/products/home/warm-ribbed-candle-still-life.webp', w: 1200, h: 800, alt: 'Two lit candles in ribbed amber and clear glass jars', meta: 'Soy & beeswax blend' },
  { title: 'The Olive Branch Mug', price: 32, category: 'home', image: 'assets/products/home/fluted-olive-branch-ceramic-mug.webp', w: 1097, h: 1200, alt: 'Fluted cream ceramic mug painted with olive branches', meta: 'Fluted ceramic, painted branches' } // draft price
];
let PRODUCTS = [];

const IMAGE_METADATA = new Map(
  PRODUCT_METADATA.map(p => [
    p.image,
    {
      w: p.w,
      h: p.h,
      alt: p.alt,
      crop: p.crop
    }
  ])
);
const SORTS = {
  featured: null, // the order of the list above
  'price-asc': (a, b) => a.price - b.price,
  'price-desc': (a, b) => b.price - a.price,
  name: (a, b) => a.title.replace(/^The /, '').localeCompare(b.title.replace(/^The /, ''), 'en')
};

const shopGrid = document.getElementById('shopGrid');
const shopCount = document.getElementById('shopCount');
const sortSelect = document.getElementById('sortSelect');
const filterChips = document.querySelectorAll('.filter-chip');

const searchForm = document.getElementById('productSearchForm');
const searchInput = document.getElementById('productSearch');
const clearSearch = document.getElementById('clearSearch');

let currentQuery = '';
let loadState = 'loading';
let latestRequest = 0;

function shopCardHTML(p, index) {
  const t = escapeHTML(p.title);
  return `
    <li class="product-card shop-card">
      <div class="pc-media">
        <img src="${escapeHTML(p.image)}" alt="${escapeHTML(p.alt)}" width="${p.w}" height="${p.h}"${p.crop === 'top' ? ' class="crop-top"' : ''}${index < 8 ? '' : ' loading="lazy"'}>
        <button class="wish-btn" aria-label="Save ${t}" aria-pressed="${wishlist.has(p.title)}">${HEART_ICON}</button>
      </div>
      <div class="shop-line">
        <h2 class="pc-title">${t}</h2>
        <span class="shop-price">$${p.price}</span>
      </div>
      <p class="pc-desc">${escapeHTML(p.meta)}</p>
      <button class="btn btn-soft add-to-bag" data-product-id="${p.id}" data-name="${t}" aria-label="Add to bag: ${t}">${BAG_ICON}Add to bag</button>
    </li>`;
}

/* ---------- Filter (kept in the address, e.g. products.html#home) ---------- */
let category = 'all';


function readCategory() {
  const hash = location.hash.slice(1);
  const validCategories = ['all', 'clothing', 'accessories', 'home'];

  if (hash === '') {
    category = 'all';
  } else if (validCategories.includes(hash)) {
    category = hash;
  }
}



function renderProducts() {
  filterChips.forEach(chip => {
    const own = chip.dataset.category;
    const active = own === category;

    chip.classList.toggle('is-active', active);

    if (active) {
      chip.setAttribute('aria-current', 'true');
    } else {
      chip.removeAttribute('aria-current');
    }

    chip.setAttribute('href', active ? '#all' : `#${own}`);
  });

  if (loadState !== 'success') {
    return;
  }

  const list = PRODUCTS.filter(
    p => category === 'all' || p.category === category
  );

  const compare = SORTS[sortSelect.value];

  if (compare) {
    list.sort(compare);
  }

  shopGrid.innerHTML = list.map(shopCardHTML).join('');

  if (list.length === 0 && currentQuery) {
    shopCount.textContent = 'No products match your search.';
  } else {
    shopCount.textContent =
      `${list.length} product${list.length === 1 ? '' : 's'}`;
  }
}


addEventListener('hashchange', () => {
  const before = category;
  readCategory();
  if (category !== before) renderProducts();
});
sortSelect.addEventListener('change', renderProducts);



async function loadProducts(query = '') {
  const requestId = ++latestRequest;

  currentQuery = query.trim();
  loadState = 'loading';

  PRODUCTS = [];
  shopGrid.replaceChildren();
  shopCount.textContent = 'Loading products...';

  const params = new URLSearchParams();

  if (currentQuery) {
    params.set('q', currentQuery);
  }

  const url = params.toString()
    ? `/api/products?${params.toString()}`
    : '/api/products';

  try {
    const response = await fetch(url);

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }

    const data = await response.json();

    if (!Array.isArray(data)) {
      throw new Error('Invalid product response');
    }

    if (requestId !== latestRequest) {
      return;
    }

    PRODUCTS = data.map(p => {
      const metadata = IMAGE_METADATA.get(p.image_path);

      return {
        id: p.id,
        title: p.title,
        price: p.price_cents / 100,
        category: p.category,
        image: p.image_path,
        meta: p.description,
        w: metadata?.w ?? 900,
        h: metadata?.h ?? 1200,
        alt: metadata?.alt ?? p.title,
        crop: metadata?.crop ?? ''
      };
    });

    loadState = 'success';

    readCategory();
    renderProducts();

  } catch (error) {
    if (requestId !== latestRequest) {
      return;
    }

    loadState = 'error';
    PRODUCTS = [];

    shopGrid.replaceChildren();
    shopCount.textContent = 'Unable to load products.';

    console.error('Product API error:', error);
  }
}


searchForm.addEventListener('submit', event => {
  event.preventDefault();
  loadProducts(searchInput.value);
});


clearSearch.addEventListener('click', () => {
  searchInput.value = '';
  loadProducts();
  searchInput.focus();
});

const searchToggle = document.getElementById('searchToggle');

searchToggle.addEventListener('click', () => {
  const isOpening = searchForm.hidden;

  searchForm.hidden = !isOpening;

  searchToggle.setAttribute(
    'aria-expanded',
    String(isOpening)
  );

  if (isOpening) {
    searchInput.focus();
  }
});
const pageParams = new URLSearchParams(window.location.search);

if (pageParams.get('search') === '1') {
  searchForm.hidden = false;
  searchToggle.setAttribute('aria-expanded', 'true');
  searchInput.focus();
}
loadProducts();
