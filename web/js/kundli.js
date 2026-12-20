/**
 * AI Astrologer JI - Kundli & Numerology Page Logic
 */

let currentTab = 'kundli';
let kundliData = null;
let numerologyData = null;
let kundliLanguage = localStorage.getItem('jyotish_lang') || 'en';

function setKundliLang(lang) {
  kundliLanguage = lang;
  setLanguage(lang);
  // Update form labels
  updateFormLabels();
}

function updateFormLabels() {
  const isHi = kundliLanguage === 'hi';
  const el = (id) => document.getElementById(id);
  if (el('pageTitle')) el('pageTitle').textContent = isHi ? 'AI एस्ट्रोलॉजर जी से बात करें' : 'Talk to AI Astrologer JI';
  if (el('nameLbl')) el('nameLbl').textContent = isHi ? 'पूरा नाम' : 'Full Name';
  if (el('dateLbl')) el('dateLbl').textContent = isHi ? 'जन्म तिथि' : 'Birth Date';
  if (el('timeLbl')) el('timeLbl').textContent = isHi ? 'जन्म समय' : 'Birth Time';
  if (el('placeLbl')) el('placeLbl').textContent = isHi ? 'जन्म स्थान' : 'Birth City / Place';
  if (el('generateBtn')) el('generateBtn').textContent = isHi ? '💬 AI एस्ट्रोलॉजर जी से बात करें' : '💬 Talk to AI Astrologer JI';
}

function switchTab(tab) {
  currentTab = (tab === 'num' || tab === 'numerology') ? 'numerology' : tab;
  const activeKey = currentTab === 'numerology' ? 'num' : currentTab;
  ['kundli', 'num', 'both'].forEach(t => {
    const btn = document.getElementById(`tab-${t}`);
    if (btn) btn.classList.toggle('active', t === activeKey);
  });
  
  const timeGroup = document.getElementById('timeGroup');
  const placeGroup = document.getElementById('placeGroup');
  const tzGroup = document.getElementById('tzGroup');
  const coordsGroup = document.getElementById('coordsGroupK');
  
  if (currentTab === 'numerology') {
    if (timeGroup) timeGroup.style.display = 'none';
    if (placeGroup) placeGroup.style.display = 'none';
    if (tzGroup) tzGroup.style.display = 'none';
    if (coordsGroup) coordsGroup.style.display = 'none';
  } else {
    if (timeGroup) timeGroup.style.display = '';
    if (placeGroup) placeGroup.style.display = '';
    if (tzGroup) tzGroup.style.display = '';
  }
}

async function generateReport() {
  const name = document.getElementById('birthName')?.value?.trim();
  const date = document.getElementById('birthDate')?.value;
  const btn = document.getElementById('generateBtn');
  
  if (!name || !date) {
    showToast('Please enter your name and birth date', 'error');
    return;
  }
  
  btn.disabled = true;
  btn.textContent = '⏳ Calculating...';
  
  const results = {};
  
  try {
    // Kundli generation
    if (currentTab !== 'numerology') {
      const time = document.getElementById('birthTime')?.value || '12:00';
      let lat = parseFloat(document.getElementById('birthLat')?.value);
      let lon = parseFloat(document.getElementById('birthLon')?.value);
      const tz = parseFloat(document.getElementById('tzOffset')?.value || '5.5');
      const place = document.getElementById('birthPlace')?.value?.trim() || '';
      
      // Auto-geocode if city name is typed but coordinates not selected
      if ((isNaN(lat) || isNaN(lon)) && place) {
        try {
          showToast('Finding coordinates for ' + place + '...', 'info');
          const url = `https://nominatim.openstreetmap.org/search?q=${encodeURIComponent(place)}&format=json&limit=1`;
          const resp = await fetch(url);
          const data = await resp.json();
          if (data && data.length > 0) {
            lat = parseFloat(data[0].lat);
            lon = parseFloat(data[0].lon);
            const bl = document.getElementById('birthLat');
            const bln = document.getElementById('birthLon');
            if (bl) bl.value = lat.toFixed(4);
            if (bln) bln.value = lon.toFixed(4);
            const coordGroup = document.getElementById('coordsGroupK');
            if (coordGroup) coordGroup.style.display = 'grid';
          }
        } catch (e) {
          console.warn('City lookup fallback:', e);
        }
      }
      
      if (isNaN(lat) || isNaN(lon)) {
        showToast('Please select a city from suggestions or enter coordinates', 'error');
        btn.disabled = false;
        btn.textContent = kundliLanguage === 'hi' ? '💬 AI एस्ट्रोलॉजर जी से बात करें' : '💬 Talk to AI Astrologer JI';
        return;
      }
      
      const kundliResp = await fetch('/api/v1/astrology/kundli', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name, birth_date: date, birth_time: time, birth_place: place, lat, lon, tz_offset: tz, language: kundliLanguage })
      });
      
      if (!kundliResp.ok) throw new Error(await kundliResp.text());
      kundliData = await kundliResp.json();
      results.kundli = kundliData;
    }
    
    // Numerology generation
    if (currentTab !== 'kundli') {
      const numResp = await fetch('/api/v1/numerology/report', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name, birth_date: date, language: kundliLanguage })
      });
      
      if (!numResp.ok) throw new Error(await numResp.text());
      numerologyData = await numResp.json();
      results.numerology = numerologyData;
    }
    
    renderResults(results);
    showToast('Reading generated successfully! 🌟', 'success');
    
    // Save to localStorage for chat context
    if (kundliData) localStorage.setItem('jyotish_kundli', JSON.stringify(kundliData));
    if (numerologyData) localStorage.setItem('jyotish_numerology', JSON.stringify(numerologyData));
    
  } catch (e) {
    console.error(e);
    showToast('Error: ' + e.message, 'error');
  } finally {
    btn.disabled = false;
    btn.textContent = kundliLanguage === 'hi' ? '💬 AI एस्ट्रोलॉजर जी से बात करें' : '💬 Talk to AI Astrologer JI';
  }
}

function renderResults(results) {
  const panel = document.getElementById('resultsPanel');
  const ctaLabel = kundliLanguage === 'hi' ? '💬 AI एस्ट्रोलॉजर जी से बात करें →' : '💬 Talk to AI Astrologer JI →';
  let html = `
    <div style="margin-bottom:16px;text-align:center;">
      <a href="/chat-app" class="btn btn-gold" style="width:100%;justify-content:center;padding:14px;font-size:15px;">
        ${ctaLabel}
      </a>
    </div>
  `;
  
  if (results.kundli) {
    html += renderKundli(results.kundli);
  }
  if (results.numerology) {
    html += renderNumerology(results.numerology);
  }
  
  html += `
    <div style="margin-top:16px;text-align:center;">
      <a href="/chat-app" class="btn btn-gold" style="width:100%;justify-content:center;padding:14px;font-size:15px;">
        ${ctaLabel}
      </a>
    </div>
  `;
  
  panel.innerHTML = html;
  if (window.innerWidth <= 768) {
    panel.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
}

function renderKundli(data) {
  const isHi = kundliLanguage === 'hi';
  const lagna = data.lagna || {};
  const planets = data.planets || {};
  const dashas = data.vimshottari_dasha || [];
  const currentDashaIndex = dashas.findIndex((dasha) => dasha.is_current);
  const firstVisibleDasha = currentDashaIndex < 0 ? 0 : Math.max(0, currentDashaIndex - 2);
  const visibleDashas = dashas.slice(firstVisibleDasha, firstVisibleDasha + 6);
  
  return `
    <!-- Birth Info Card -->
    <div class="glass-card gold-border" style="padding:24px;margin-bottom:16px;">
      <div style="display:flex;align-items:center;gap:16px;margin-bottom:20px;">
        <div style="width:56px;height:56px;background:var(--saffron-gradient);border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:24px;box-shadow:0 0 20px rgba(255,111,0,0.4);">🌐</div>
        <div>
          <h2 style="font-family:var(--font-heading);color:var(--gold);font-size:20px;">${escapeHTML(data.name)}</h2>
          <p style="color:var(--text-muted);font-size:13px;">${escapeHTML(data.birth_date)} · ${escapeHTML(data.birth_time)} · ${escapeHTML(data.birth_place || '')}</p>
        </div>
      </div>
      <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:12px;">
        <div style="text-align:center;padding:12px;background:rgba(45,27,105,0.3);border-radius:12px;">
          <div style="font-size:10px;color:var(--text-muted);text-transform:uppercase;letter-spacing:1px;margin-bottom:6px;">${isHi?'लग्न':'Lagna'}</div>
          <div style="font-size:14px;color:var(--gold);font-weight:600;">${escapeHTML(isHi ? lagna.rashi_hi : lagna.rashi)}</div>
          <div style="font-size:11px;color:var(--text-muted);">${escapeHTML(lagna.degree)}°</div>
        </div>
        <div style="text-align:center;padding:12px;background:rgba(45,27,105,0.3);border-radius:12px;">
          <div style="font-size:10px;color:var(--text-muted);text-transform:uppercase;letter-spacing:1px;margin-bottom:6px;">${isHi?'चंद्र राशि':'Moon Sign'}</div>
          <div style="font-size:14px;color:var(--gold);font-weight:600;">${escapeHTML(data.moon_sign)}</div>
        </div>
        <div style="text-align:center;padding:12px;background:rgba(45,27,105,0.3);border-radius:12px;">
          <div style="font-size:10px;color:var(--text-muted);text-transform:uppercase;letter-spacing:1px;margin-bottom:6px;">${isHi?'नक्षत्र':'Nakshatra'}</div>
          <div style="font-size:14px;color:var(--gold);font-weight:600;">${escapeHTML(data.moon_nakshatra)}</div>
        </div>
      </div>
    </div>

    <!-- Planets Grid -->
    <div class="glass-card gold-border" style="padding:24px;margin-bottom:16px;">
      <h3 style="font-family:var(--font-heading);color:var(--gold);font-size:16px;margin-bottom:16px;">
        🪐 ${isHi ? 'ग्रहों की स्थिति' : 'Planetary Positions'}
      </h3>
      <div class="planet-grid">
        ${Object.entries(planets).map(([planet, data]) => {
          if (!data || data.error) return '';
          const icon = PLANET_ICONS[planet] || '⭐';
          const rashi = isHi ? data.rashi_hi : data.rashi;
          const nak = isHi ? data.nakshatra_hi : data.nakshatra;
          return `
            <div class="planet-card">
              <div class="planet-icon" style="font-size:20px;margin-bottom:4px;">${icon}</div>
              <div class="planet-name">${escapeHTML(planet)}</div>
              <div class="planet-rashi">${escapeHTML(rashi)}</div>
              <div class="planet-deg">${escapeHTML(data.degree)}°</div>
              <div class="planet-nak">${escapeHTML(nak)}</div>
            </div>
          `;
        }).join('')}
      </div>
    </div>

    <!-- Vimshottari Dasha -->
    <div class="glass-card gold-border" style="padding:24px;margin-bottom:16px;">
      <h3 style="font-family:var(--font-heading);color:var(--gold);font-size:16px;margin-bottom:16px;">
        ⏳ ${isHi ? 'विंशोत्तरी दशा' : 'Vimshottari Dasha'}
      </h3>
      <div class="dasha-list">
        ${visibleDashas.map((d) => `
          <div class="dasha-item" style="${d.is_current?'border-left-color:var(--gold);background:rgba(255,215,0,0.08);':''}">
            <span style="font-size:16px;">${PLANET_ICONS[d.planet] || '⭐'}</span>
            <span class="dasha-planet">${escapeHTML(d.planet)}</span>
            <span class="dasha-years">${escapeHTML(d.years)} ${isHi?'वर्ष':'yrs'}</span>
            <span class="dasha-start">${escapeHTML(d.start)}</span>
            ${d.is_current?`<span class="badge badge-gold" style="margin-left:4px;">${isHi?'वर्तमान':'Current'}</span>`:''}
          </div>
        `).join('')}
      </div>
    </div>
  `;
}

function renderNumerology(data) {
  const isHi = kundliLanguage === 'hi';
  const lp = data.life_path || {};
  
  return `
    <div class="glass-card gold-border" style="padding:24px;margin-bottom:16px;">
      <h3 style="font-family:var(--font-heading);color:var(--gold);font-size:16px;margin-bottom:16px;">
        🔢 ${isHi ? 'अंकशास्त्र रिपोर्ट' : 'Numerology Report'}
      </h3>
      <div class="num-grid" style="margin-bottom:20px;">
        <div class="num-card">
          <span class="num-value">${escapeHTML(lp.number)}</span>
          <span class="num-label">${isHi?'जीवन पथ':'Life Path'}</span>
        </div>
        <div class="num-card">
          <span class="num-value">${escapeHTML(data.destiny_number)}</span>
          <span class="num-label">${isHi?'भाग्य':'Destiny'}</span>
        </div>
        <div class="num-card">
          <span class="num-value">${escapeHTML(data.soul_urge_number)}</span>
          <span class="num-label">${isHi?'आत्मा':'Soul Urge'}</span>
        </div>
        <div class="num-card">
          <span class="num-value">${escapeHTML(data.personality_number)}</span>
          <span class="num-label">${isHi?'व्यक्तित्व':'Personality'}</span>
        </div>
        <div class="num-card">
          <span class="num-value">${escapeHTML(data.birthday_number)}</span>
          <span class="num-label">${isHi?'जन्मदिन':'Birthday'}</span>
        </div>
        <div class="num-card">
          <span class="num-value">${escapeHTML(data.power_number)}</span>
          <span class="num-label">${isHi?'शक्ति':'Power'}</span>
        </div>
      </div>
      
      <div style="background:rgba(255,111,0,0.08);border:1px solid rgba(255,111,0,0.2);border-radius:12px;padding:16px;margin-bottom:16px;">
        <p style="font-size:12px;color:var(--saffron-light);font-weight:600;margin-bottom:6px;">
          ${isHi?'जीवन पथ संख्या':'Life Path Number'} ${escapeHTML(lp.number)}
        </p>
        <p style="font-size:14px;color:var(--star-white);line-height:1.7;">${escapeHTML(lp.meaning)}</p>
      </div>
      
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;">
        <div style="padding:12px;background:rgba(45,27,105,0.3);border-radius:10px;">
          <p style="font-size:11px;color:var(--text-muted);margin-bottom:6px;">🎨 ${isHi?'शुभ रंग':'Lucky Colors'}</p>
          <div style="display:flex;flex-wrap:wrap;gap:4px;">
            ${(data.lucky_colors || []).map(c => `<span class="badge badge-gold">${escapeHTML(c)}</span>`).join('')}
          </div>
        </div>
        <div style="padding:12px;background:rgba(45,27,105,0.3);border-radius:10px;">
          <p style="font-size:11px;color:var(--text-muted);margin-bottom:6px;">💎 ${isHi?'शुभ रत्न':'Lucky Gemstones'}</p>
          <div style="display:flex;flex-wrap:wrap;gap:4px;">
            ${(data.lucky_gemstones || []).map(g => `<span class="badge badge-pink">${escapeHTML(g)}</span>`).join('')}
          </div>
        </div>
      </div>
    </div>
  `;
}
