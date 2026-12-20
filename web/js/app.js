/**
 * AI Astrologer JI - Shared App Utilities
 */

const API_BASE = '/api/v1';
let currentToken = localStorage.getItem('jyotish_token');
let currentUser = null;
let currentLanguage = localStorage.getItem('jyotish_lang') || 'en';

// ========== Auth / Session ==========

async function initSession() {
  if (!currentToken) {
    try {
      const resp = await fetch(`${API_BASE}/auth/guest`, { method: 'POST' });
      if (!resp.ok) throw new Error(`Guest session failed (${resp.status})`);
      const data = await resp.json();
      currentToken = data.token;
      localStorage.setItem('jyotish_token', currentToken);
      localStorage.setItem('jyotish_session', data.session_id);
      return data;
    } catch (e) {
      console.warn('Could not init session:', e);
      return null;
    }
  }
  return null;
}

async function getStatus() {
  try {
    const resp = await fetch(`${API_BASE}/auth/status`, {
      headers: { Authorization: `Bearer ${currentToken}` },
    });
    if (resp.ok) {
      currentUser = await resp.json();
      return currentUser;
    }
    if (resp.status === 401) {
      currentToken = null;
      currentUser = null;
      localStorage.removeItem('jyotish_token');
      localStorage.removeItem('jyotish_session');
    }
  } catch (e) {
    console.warn('Could not load session status:', e);
  }
  return null;
}

async function login() {
  const email = document.getElementById('loginEmail')?.value?.trim();
  const password = document.getElementById('loginPassword')?.value;
  if (!email || !password) {
    showToast('Enter your email and password', 'error');
    return;
  }

  try {
    const resp = await fetch(`${API_BASE}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password }),
    });
    const data = await resp.json();
    if (!resp.ok) throw new Error(data.detail || 'Login failed');

    currentToken = data.token;
    localStorage.setItem('jyotish_token', currentToken);
    currentUser = data;
    closeModal('loginModal');
    showToast('Logged in successfully', 'success');
  } catch (e) {
    showToast(e.message, 'error');
  }
}

async function guestMode() {
  if (currentToken && !(await getStatus())) currentToken = null;
  if (!currentToken) {
    const session = await initSession();
    if (!session) {
      showToast('Could not start a guest session', 'error');
      return;
    }
  }
  closeModal('loginModal');
  showToast('Continuing as guest', 'success');
}

// ========== City Search (using free Nominatim API) ==========

let citySearchTimeout;

async function searchCities(query, inputId = null, suggestionsId = null, latId = null, lonId = null) {
  // Auto-detect targets based on available DOM elements
  if (!inputId || (inputId === 'birthPlace' && !document.getElementById('birthPlace') && document.getElementById('ctxCity'))) {
    if (document.getElementById('ctxCity')) {
      inputId = 'ctxCity';
      suggestionsId = 'citySuggestions';
      latId = 'ctxLat';
      lonId = 'ctxLon';
    } else {
      inputId = 'birthPlace';
      suggestionsId = 'citySuggestionsK';
      latId = 'birthLat';
      lonId = 'birthLon';
    }
  } else {
    suggestionsId = suggestionsId || (inputId === 'ctxCity' ? 'citySuggestions' : 'citySuggestionsK');
    latId = latId || (inputId === 'ctxCity' ? 'ctxLat' : 'birthLat');
    lonId = lonId || (inputId === 'ctxCity' ? 'ctxLon' : 'birthLon');
  }

  if (!query || query.trim().length < 3) {
    const sugg = document.getElementById(suggestionsId);
    if (sugg) sugg.style.display = 'none';
    return;
  }
  
  clearTimeout(citySearchTimeout);
  citySearchTimeout = setTimeout(async () => {
    try {
      const url = `https://nominatim.openstreetmap.org/search?q=${encodeURIComponent(query.trim())}&format=json&limit=6&addressdetails=1`;
      const resp = await fetch(url, { headers: { 'Accept-Language': 'en' } });
      const results = await resp.json();
      
      const sugg = document.getElementById(suggestionsId);
      if (!sugg) return;
      
      if (!results || results.length === 0) {
        const empty = document.createElement('div');
        empty.textContent = 'No cities found. Try another spelling.';
        empty.style.cssText = 'padding:10px 16px;color:var(--text-muted);font-size:12px;';
        sugg.replaceChildren(empty);
        sugg.style.display = 'block';
        return;
      }
      
      const entries = results.flatMap((result) => {
        const lat = Number(result.lat);
        const lon = Number(result.lon);
        if (!Number.isFinite(lat) || !Number.isFinite(lon) || Math.abs(lat) > 90 || Math.abs(lon) > 180) return [];

        const displayName = String(result.display_name || '');
        const cityName = displayName.split(',')[0].trim();
        const item = document.createElement('div');
        item.style.cssText = 'padding:10px 16px;cursor:pointer;border-bottom:1px solid rgba(255,215,0,0.1);transition:background 0.2s;';
        item.addEventListener('mouseenter', () => { item.style.background = 'rgba(255,111,0,0.15)'; });
        item.addEventListener('mouseleave', () => { item.style.background = 'transparent'; });
        item.addEventListener('click', () => selectCity(cityName, lat, lon, suggestionsId, inputId, latId, lonId));

        const label = document.createElement('div');
        label.textContent = displayName.split(',').slice(0, 3).join(', ');
        label.style.cssText = 'color:var(--star-white);font-size:13px;font-weight:500;';
        const coordinates = document.createElement('div');
        coordinates.textContent = `📍 ${lat.toFixed(4)}°, ${lon.toFixed(4)}°`;
        coordinates.style.cssText = 'color:var(--text-muted);font-size:11px;';
        item.append(label, coordinates);
        return [item];
      });
      sugg.replaceChildren(...entries);
      sugg.style.display = 'block';
    } catch (e) {
      console.error('City search failed:', e);
    }
  }, 400);
}

function selectCity(name, lat, lon, suggestionsId, inputId, latId, lonId) {
  const inp = document.getElementById(inputId) || document.getElementById('ctxCity') || document.getElementById('birthPlace');
  if (inp) inp.value = name;
  
  const latInp = document.getElementById(latId) || document.getElementById('ctxLat') || document.getElementById('birthLat');
  const lonInp = document.getElementById(lonId) || document.getElementById('ctxLon') || document.getElementById('birthLon');
  if (latInp) latInp.value = parseFloat(lat).toFixed(4);
  if (lonInp) lonInp.value = parseFloat(lon).toFixed(4);
  
  const coordRow = document.getElementById('coordsRow') || document.getElementById('coordsGroupK');
  if (coordRow) coordRow.style.display = 'grid';
  
  const sugg = document.getElementById(suggestionsId) || document.getElementById('citySuggestions') || document.getElementById('citySuggestionsK');
  if (sugg) sugg.style.display = 'none';
}

function setCity(name, lat, lon) {
  const bp = document.getElementById('birthPlace');
  if (bp) bp.value = name;
  const bl = document.getElementById('birthLat');
  if (bl) bl.value = lat;
  const bln = document.getElementById('birthLon');
  if (bln) bln.value = lon;
  document.getElementById('coordsGroupK').style.display = 'grid';
}

// ========== Toast notifications ==========

function showToast(message, type = 'info', duration = 3500) {
  const toast = document.getElementById('toast');
  if (!toast) return;
  toast.textContent = message;
  toast.className = `toast toast-${type} show`;
  setTimeout(() => { toast.classList.remove('show'); }, duration);
}

// ========== Modal ==========

function openModal(id) {
  const el = document.getElementById(id);
  if (el) el.classList.add('open');
}

function closeModal(id) {
  const el = document.getElementById(id);
  if (el) el.classList.remove('open');
}

// Close modals on overlay click
document.addEventListener('click', (e) => {
  if (e.target.classList.contains('modal-overlay')) {
    e.target.classList.remove('open');
  }
});

// ========== Language ==========

function setLanguage(lang) {
  currentLanguage = lang;
  localStorage.setItem('jyotish_lang', lang);
  
  document.getElementById('langEnBtn')?.classList.toggle('active', lang === 'en');
  document.getElementById('langHiBtn')?.classList.toggle('active', lang === 'hi');
}

// ========== Utility ==========

function autoResize(textarea) {
  textarea.style.height = 'auto';
  textarea.style.height = Math.min(textarea.scrollHeight, 120) + 'px';
}

function formatMarkdown(text) {
  // Simple markdown to HTML conversion
  return escapeHTML(String(text))
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/g, '<em>$1</em>')
    .replace(/^### (.*$)/gm, '<h3 style="color:var(--gold);margin:8px 0 4px;">$1</h3>')
    .replace(/^## (.*$)/gm, '<h3 style="color:var(--gold);margin:8px 0 4px;">$1</h3>')
    .replace(/^# (.*$)/gm, '<h3 style="color:var(--saffron-light);margin:12px 0 6px;">$1</h3>')
    .replace(/^- (.*$)/gm, '<li style="margin:2px 0;">$1</li>')
    .replace(/(<li.*<\/li>)+/g, '<ul style="padding-left:16px;margin:8px 0;">$&</ul>')
    .replace(/\n\n/g, '<br><br>')
    .replace(/\n/g, '<br>');
}

function escapeHTML(value) {
  return String(value).replace(/[&<>"']/g, (character) => ({
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#39;',
  })[character]);
}

// ========== Planet Icons ==========

const PLANET_ICONS = {
  Sun: '☀️', Moon: '🌙', Mars: '♂️', Mercury: '☿️',
  Jupiter: '♃', Venus: '♀️', Saturn: '♄', Rahu: '🌑', Ketu: '☄️',
  Uranus: '⛢', Neptune: '♆'
};

// Restore language on load
window.addEventListener('DOMContentLoaded', () => {
  const saved = localStorage.getItem('jyotish_lang');
  if (saved) setLanguage(saved);
});
