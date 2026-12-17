/* =========================================================
   ya da — sign-in page (login.html)
   Talks to the FastAPI routes in app/auth.py:
   POST /auth/login, POST /auth/register, GET /auth/me, POST /auth/logout
   ========================================================= */
const $ = id => document.getElementById(id);

const form = $('authForm');
const emailInput = $('email');
const passwordInput = $('password');
const submitBtn = $('submitBtn');
const authMsg = $('authMsg');

/* ---------- Texts of the two modes ---------- */
const MODES = {
  signin: {
    page: 'Sign in — ya da',
    eyebrow: 'Member sign in',
    title: 'Welcome back to',
    lede: 'Access your saved comparative sets, archival orders, and private showroom invitations.',
    submit: 'Sign in to your account',
    busy: 'Signing in…',
    switchText: 'New to ya da?',
    switchLabel: 'Create an account',
    switchHref: '#register'
  },
  register: {
    page: 'Create an account — ya da',
    eyebrow: 'New member',
    title: 'Create your account at',
    lede: 'Keep your saved comparative sets and orders in one place.',
    submit: 'Create account',
    busy: 'Creating account…',
    switchText: 'Already a member?',
    switchLabel: 'Sign in',
    switchHref: '#signin'
  }
};
let mode = 'signin';

function setMode(next) {
  mode = next;
  const t = MODES[mode];
  const register = mode === 'register';
  document.title = t.page;
  $('authEyebrow').textContent = t.eyebrow;
  $('authTitleText').textContent = t.title;
  $('authLede').textContent = t.lede;
  submitBtn.textContent = t.submit;
  $('switchText').textContent = t.switchText;
  $('switchLabel').textContent = t.switchLabel;
  $('switchLink').setAttribute('href', t.switchHref);
  $('passwordHint').hidden = !register;
  passwordInput.autocomplete = register ? 'new-password' : 'current-password';
  document.querySelectorAll('[data-signin-only]').forEach(el => { el.hidden = register; });
  clearErrors();
}

const modeFromHash = () => (location.hash === '#register' ? 'register' : 'signin');
addEventListener('hashchange', () => {
  if (location.hash !== '#register' && location.hash !== '#signin') return;
  setMode(modeFromHash());
  $('authTitle').focus();
});

/* ---------- Session token ----------
   "Remember me" keeps it after the browser closes. How long it stays valid is decided
   by the server (SESSION_TTL_SECONDS in app/sessions.py). */
const TOKEN_KEY = 'yada-session';

function readToken() {
  return sessionStorage.getItem(TOKEN_KEY) || localStorage.getItem(TOKEN_KEY);
}
function clearToken() {
  sessionStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(TOKEN_KEY);
}
function saveToken(token, remember) {
  clearToken();
  (remember ? localStorage : sessionStorage).setItem(TOKEN_KEY, token);
}

/* ---------- API ---------- */
async function api(path, { method = 'GET', body, token } = {}) {
  const headers = {};
  if (body) headers['Content-Type'] = 'application/json';
  if (token) headers.Authorization = `Bearer ${token}`;
  const res = await fetch(path, { method, headers, body: body && JSON.stringify(body) });
  const data = await res.json().catch(() => null);
  return { ok: res.ok, status: res.status, data };
}

/* ---------- Errors ---------- */
function setFieldError(input, text) {
  $(`${input.id}Error`).textContent = text;
  if (text) input.setAttribute('aria-invalid', 'true');
  else input.removeAttribute('aria-invalid');
}
function clearErrors() {
  setFieldError(emailInput, '');
  setFieldError(passwordInput, '');
  authMsg.textContent = '';
}

const EMAIL_ERROR = 'Please enter a valid email address.';
const LENGTH_ERROR = 'Please use 8 to 128 characters.';

function validate(email, password) {
  setFieldError(emailInput, /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) ? '' : EMAIL_ERROR);
  let problem = '';
  if (!password) problem = 'Please enter your password.';
  else if (mode === 'register' && password.length < 8) problem = LENGTH_ERROR;
  setFieldError(passwordInput, problem);

  const firstInvalid = form.querySelector('[aria-invalid="true"]');
  if (firstInvalid) firstInvalid.focus();
  return !firstInvalid;
}

function showServerError({ status, data }) {
  if (status === 401) {
    authMsg.textContent = 'The email or password is incorrect.';
  } else if (status === 409) {
    setFieldError(emailInput, 'This email already has an account. Please sign in instead.');
    emailInput.focus();
  } else if (status === 422) {
    const fields = Array.isArray(data?.detail) ? data.detail.map(d => d.loc?.[1]) : [];
    if (fields.includes('email')) setFieldError(emailInput, EMAIL_ERROR);
    if (fields.includes('password')) setFieldError(passwordInput, LENGTH_ERROR);
    if (!form.querySelector('[aria-invalid="true"]')) authMsg.textContent = 'Please check your details and try again.';
  } else {
    authMsg.textContent = 'Something went wrong on our side. Please try again.';
  }
}

/* ---------- Views ---------- */
function showMember(email, moveFocus) {
  $('memberEmail').textContent = email;
  $('guestView').hidden = true;
  $('memberView').hidden = false;
  document.querySelector('.auth-card').setAttribute('aria-labelledby', 'memberTitle');
  document.title = 'Your account — ya da';
  if (moveFocus) $('memberTitle').focus();
}
function showGuest() {
  $('memberView').hidden = true;
  $('guestView').hidden = false;
  document.querySelector('.auth-card').setAttribute('aria-labelledby', 'authTitle');
  setMode(modeFromHash());
}

/* ---------- Submit ---------- */
let busy = false;

form.addEventListener('submit', async e => {
  e.preventDefault();
  if (busy) return;
  clearErrors();

  const email = emailInput.value.trim();
  const password = passwordInput.value;
  if (!validate(email, password)) return;

  const sentMode = mode;
  busy = true;
  submitBtn.disabled = true;
  submitBtn.textContent = MODES[sentMode].busy;

  try {
    if (sentMode === 'register') {
      const created = await api('/auth/register', { method: 'POST', body: { email, password } });
      if (!created.ok) return showServerError(created);
    }
    const login = await api('/auth/login', { method: 'POST', body: { email, password } });
    if (!login.ok) return showServerError(login);

    saveToken(login.data.access_token, sentMode === 'signin' && $('remember').checked);
    form.reset();
    setPeek(false);
    showMember(login.data.email, true);
  } catch {
    authMsg.textContent = 'We couldn’t reach the server. Please try again.';
  } finally {
    busy = false;
    submitBtn.disabled = false;
    submitBtn.textContent = MODES[mode].submit;
  }
});

[emailInput, passwordInput].forEach(input => input.addEventListener('input', () => setFieldError(input, '')));

/* ---------- Sign out ---------- */
$('logoutBtn').addEventListener('click', async () => {
  const token = readToken();
  try {
    const res = await api('/auth/logout', { method: 'POST', token });
    // 401 means the session had already ended, which is also signed out
    if (!res.ok && res.status !== 401) throw new Error(`logout ${res.status}`);
  } catch {
    showToast('We couldn’t sign you out. Please try again.');
    return;
  }
  clearToken();
  showGuest();
  $('authTitle').focus();
  showToast('You are signed out');
});

/* ---------- Show / hide password ---------- */
const peekBtn = $('peekBtn');
function setPeek(visible) {
  passwordInput.type = visible ? 'text' : 'password';
  peekBtn.setAttribute('aria-pressed', visible);
}
peekBtn.addEventListener('click', () => setPeek(passwordInput.type === 'password'));

/* ---------- In the design, but not in the backend yet ---------- */
$('forgotBtn').addEventListener('click', () => showToast('Password reset is not available yet'));
$('magicBtn').addEventListener('click', () => showToast('Magic link sign-in is not available yet'));

/* ---------- Toast ---------- */
const toast = $('toast');
let toastTimer;
function showToast(msg) {
  toast.textContent = msg;
  toast.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove('show'), 2600);
}

/* ---------- Mobile menu (same behaviour as main.js) ---------- */
const menuToggle = $('menuToggle');
const mobileMenu = $('mobileMenu');
function setMenu(open) {
  menuToggle.setAttribute('aria-expanded', open);
  menuToggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
  mobileMenu.hidden = !open;
}
menuToggle.addEventListener('click', () => setMenu(menuToggle.getAttribute('aria-expanded') !== 'true'));
document.addEventListener('keydown', e => { if (e.key === 'Escape') setMenu(false); });

/* ---------- Start ---------- */
$('year').textContent = new Date().getFullYear();
setMode(modeFromHash());

(async function restoreSession() {
  const token = readToken();
  if (!token) return;
  try {
    const me = await api('/auth/me', { token });
    if (me.ok) showMember(me.data.email, false);
    else if (me.status === 401) clearToken();
  } catch { /* server unreachable: keep the form, the token is checked again next time */ }
})();
