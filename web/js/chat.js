/**
 * AI Astrologer JI - Chat Page Logic
 */

let chatSessionId = null;
let chatLanguage = localStorage.getItem('jyotish_lang') || 'en';
let isSending = false;
let kundliContext = null;
let numerologyContext = null;
let messagesData = [];
let selectedModel = localStorage.getItem('jyotish_model') || '';

const QUICK_QUESTIONS_EN = [
  "What does my Moon sign reveal?",
  "When will my luck improve?",
  "Career guidance for this year?",
  "Best gemstone for me?",
  "What is my current dasha period?",
  "Love and relationship prediction?",
];

const QUICK_QUESTIONS_HI = [
  "मेरी चंद्र राशि क्या बताती है?",
  "मेरा भाग्य कब बदलेगा?",
  "इस वर्ष करियर कैसा रहेगा?",
  "मेरे लिए सबसे अच्छा रत्न कौन सा है?",
  "मेरी वर्तमान दशा क्या है?",
  "प्रेम और विवाह का योग?",
];

// ========== Initialize ==========

window.addEventListener('DOMContentLoaded', async () => {
  loadSavedContext();
  const hasValidKundli = !!(kundliContext && kundliContext.birth_date && kundliContext.birth_time && kundliContext.planets);
  const hasValidNum = !!(numerologyContext && numerologyContext.birth_date && numerologyContext.life_path);
  if (!hasValidKundli && !hasValidNum) {
    localStorage.removeItem('jyotish_kundli');
    localStorage.removeItem('jyotish_numerology');
    window.location.replace('/kundli-app');
    return;
  }
  renderQuickQuestions();
  if (currentToken) await getStatus();
  await initSession();
  await updateChatCounter();
});

function loadSavedContext() {
  const savedKundli = localStorage.getItem('jyotish_kundli');
  const savedNum = localStorage.getItem('jyotish_numerology');
  if (savedKundli) {
    kundliContext = JSON.parse(savedKundli);
    showContextBadge(kundliContext.name + "'s Kundli");
  }
  if (savedNum) {
    numerologyContext = JSON.parse(savedNum);
    if (!kundliContext) showContextBadge(savedNum.name + "'s Numerology");
  }
}

function renderQuickQuestions() {
  const qs = chatLanguage === 'hi' ? QUICK_QUESTIONS_HI : QUICK_QUESTIONS_EN;
  const container = document.getElementById('quickQuestions');
  if (container) {
    container.innerHTML = qs.map(q => `
      <button class="btn btn-ghost" style="text-align:left;padding:6px 10px;font-size:12px;border-radius:8px;justify-content:flex-start;" 
        onclick="askQuestion('${q.replace(/'/g, "\\'")}')">
        ${q}
      </button>
    `).join('');
  }
  const mobileContainer = document.getElementById('mobileQuickChips');
  if (mobileContainer) {
    mobileContainer.innerHTML = qs.map(q => `
      <button class="quick-chip" onclick="askQuestion('${q.replace(/'/g, "\\'")}')">${q}</button>
    `).join('');
  }
}

function askQuestion(q) {
  const input = document.getElementById('chatInput');
  if (input) {
    input.value = q;
    autoResize(input);
    sendMessage();
  }
}

// ========== Language ==========

function setLanguage(lang) {
  chatLanguage = lang;
  localStorage.setItem('jyotish_lang', lang);
  document.getElementById('langEnBtn')?.classList.toggle('active', lang === 'en');
  document.getElementById('langHiBtn')?.classList.toggle('active', lang === 'hi');
  renderQuickQuestions();
  
  const placeholder = lang === 'hi' 
    ? 'अपना प्रश्न पूछें... (जैसे: मेरी कुंडली में करियर का योग कैसा है?)'
    : 'Ask your question... (e.g. What does my Moon sign say about my career?)';
  const inp = document.getElementById('chatInput');
  if (inp) inp.placeholder = placeholder;
}

// ========== Chat Counter ==========

async function updateChatCounter() {
  const status = currentUser || await getStatus();
  renderChatCounter(status || { free_limit: -1, chats_remaining: -1, is_premium: false });
}

function renderChatCounter(status) {
  const counter = document.getElementById('chatCounter');
  const freeInfo = document.getElementById('freeChatInfo');
  const label = status.is_premium
    ? '✨ Premium'
    : status.free_limit < 0
      ? '✨ Free Unlimited'
      : `✨ Free: ${status.chats_remaining} remaining`;
  
  if (counter) {
    counter.textContent = label;
    counter.className = 'badge badge-saffron';
  }
  if (freeInfo) {
    freeInfo.textContent = label.replace('✨ ', '');
  }
}

function showFreemiumBanner() {
  // Free unlimited access - no banner shown
}

function showSubscribeModal() {
  // Free unlimited access
}

// ========== Context Modals ==========

function openKundliContext() { openModal('kundliContextModal'); }
function openNumerologyContext() { openModal('numContextModal'); }

async function loadKundliContext() {
  const name = document.getElementById('ctxName')?.value?.trim();
  const date = document.getElementById('ctxDate')?.value;
  const time = document.getElementById('ctxTime')?.value || '12:00';
  let lat = parseFloat(document.getElementById('ctxLat')?.value);
  let lon = parseFloat(document.getElementById('ctxLon')?.value);
  const city = document.getElementById('ctxCity')?.value?.trim();
  
  if (!name || !date) {
    showToast('Please enter your name and birth date', 'error');
    return;
  }

  // Auto-geocode city if coordinates are not yet set
  if ((isNaN(lat) || isNaN(lon)) && city) {
    try {
      showToast('Finding coordinates for ' + city + '...', 'info');
      const url = `https://nominatim.openstreetmap.org/search?q=${encodeURIComponent(city)}&format=json&limit=1`;
      const resp = await fetch(url);
      const data = await resp.json();
      if (data && data.length > 0) {
        lat = parseFloat(data[0].lat);
        lon = parseFloat(data[0].lon);
        const latInp = document.getElementById('ctxLat');
        const lonInp = document.getElementById('ctxLon');
        if (latInp) latInp.value = lat.toFixed(4);
        if (lonInp) lonInp.value = lon.toFixed(4);
        const coordRow = document.getElementById('coordsRow');
        if (coordRow) coordRow.style.display = 'grid';
      }
    } catch (e) {
      console.warn('City lookup fallback:', e);
    }
  }

  if (isNaN(lat) || isNaN(lon)) {
    showToast('Please select a city from suggestions or enter coordinates', 'error');
    return;
  }
  
  showToast('Generating Kundli...', 'info');
  
  try {
    const resp = await fetch('/api/v1/astrology/kundli', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, birth_date: date, birth_time: time, birth_place: city || '', lat, lon, language: chatLanguage })
    });
    
    if (!resp.ok) throw new Error('Failed to generate Kundli');
    kundliContext = await resp.json();
    localStorage.setItem('jyotish_kundli', JSON.stringify(kundliContext));
    showContextBadge(name + (city ? ` (${city})` : '') + "'s Kundli");
    closeModal('kundliContextModal');
    showToast('Kundli loaded! AI now has your chart. 🌟', 'success');
    
    // Add system message
    addMessage('system', chatLanguage === 'hi' 
      ? `✅ ${name} (${city || 'जन्म स्थान'}) की कुंडली लोड की गई। अब AI आपकी जन्म कुंडली के आधार पर व्यक्तिगत उत्तर देगा।`
      : `✅ ${name}'s Kundli${city ? ' (' + city + ')' : ''} has been loaded. AI will now give personalized answers based on your birth chart.`);
  } catch (e) {
    showToast('Error: ' + e.message, 'error');
  }
}

async function loadNumerologyContext() {
  const name = document.getElementById('numName')?.value?.trim();
  const date = document.getElementById('numDate')?.value;
  
  if (!name || !date) {
    showToast('Please enter name and birth date', 'error');
    return;
  }
  
  try {
    const resp = await fetch('/api/v1/numerology/report', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, birth_date: date, language: chatLanguage })
    });
    
    if (!resp.ok) throw new Error((await resp.json()).detail || 'Failed to calculate numerology');
    numerologyContext = await resp.json();
    localStorage.setItem('jyotish_numerology', JSON.stringify(numerologyContext));
    showContextBadge(name + "'s Numerology");
    closeModal('numContextModal');
    showToast('Numerology loaded! 🔢', 'success');
    
    addMessage('system', chatLanguage === 'hi'
      ? `✅ ${name} का अंकशास्त्र लोड किया गया। जीवन पथ: ${numerologyContext.life_path.number}`
      : `✅ ${name}'s Numerology loaded. Life Path: ${numerologyContext.life_path.number}`);
  } catch (e) {
    showToast('Error: ' + e.message, 'error');
  }
}

function showContextBadge(text) {
  const badge = document.getElementById('loadedContextBadge');
  const nameEl = document.getElementById('contextName');
  if (badge) badge.style.display = 'block';
  if (nameEl) nameEl.textContent = text;
}

// ========== Messaging ==========

function addMessage(role, content) {
  const area = document.getElementById('messagesArea');
  if (!area) return;
  
  const div = document.createElement('div');
  
  if (role === 'system') {
    const notice = document.createElement('div');
    notice.textContent = content;
    notice.style.cssText = 'text-align:center;padding:8px;color:var(--saffron-light);font-size:12px;border-top:1px solid var(--glass-border);border-bottom:1px solid var(--glass-border);margin:8px 0;';
    div.appendChild(notice);
    area.appendChild(div);
  } else {
    div.className = `message ${role}`;
    const avatar = role === 'user' ? '👤' : '<img src="/static/images/pandit_icon.png" alt="AI Astrologer JI" class="pandit-avatar">';
    div.innerHTML = `
      <div class="message-avatar">${avatar}</div>
      <div class="message-bubble">${formatMarkdown(content)}</div>
    `;
    area.appendChild(div);
  }
  
  area.scrollTop = area.scrollHeight;
  messagesData.push({ role, content });
  return div;
}

function addTypingIndicator() {
  const area = document.getElementById('messagesArea');
  if (!area) return null;
  
  const div = document.createElement('div');
  div.className = 'message assistant';
  div.id = 'typingIndicator';
  div.innerHTML = `
    <div class="message-avatar"><img src="/static/images/pandit_icon.png" alt="AI Astrologer JI" class="pandit-avatar"></div>
    <div class="message-bubble">
      <div class="typing-indicator">
        <div class="typing-dot"></div>
        <div class="typing-dot"></div>
        <div class="typing-dot"></div>
      </div>
    </div>
  `;
  area.appendChild(div);
  area.scrollTop = area.scrollHeight;
  return div;
}

function removeTypingIndicator() {
  document.getElementById('typingIndicator')?.remove();
}

// ========== Send Message ==========

function handleEnter(e) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
}

async function sendMessage() {
  if (isSending) return;
  
  const input = document.getElementById('chatInput');
  const sendBtn = document.getElementById('sendBtn');
  const message = input?.value?.trim();
  
  if (!message) return;
  
  isSending = true;
  input.value = '';
  input.style.height = 'auto';
  if (sendBtn) sendBtn.disabled = true;
  
  // Add user message
  addMessage('user', message);
  
  // Show typing
  addTypingIndicator();
  
  try {
    if (!currentToken) {
      const data = await initSession();
      if (!data) throw new Error('Could not create session');
    }
    
    const payload = {
      message,
      language: chatLanguage,
      kundli_data: kundliContext,
      numerology_data: numerologyContext,
    };
    if (chatSessionId) payload.session_id = chatSessionId;
    
    const resp = await fetch('/api/v1/chat/send', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${currentToken}`,
      },
      body: JSON.stringify(payload),
    });
    
    removeTypingIndicator();
    
    if (!resp.ok) throw new Error((await resp.json()).detail || 'Request failed');
    
    const data = await resp.json();
    if (data.session_id) chatSessionId = data.session_id;
    
    addMessage('assistant', data.response);
    
    // Update counter
    currentUser = data;
    renderChatCounter(data);
    
    document.getElementById('aiStatus').textContent = 'AI Jyotishi · Ready to guide you';
    
  } catch (e) {
    removeTypingIndicator();
    if (e.message.includes('fetch') || e.message.includes('network') || e.message.includes('Failed')) {
      addMessage('assistant', '❌ Could not connect to the server. Make sure the backend is running on port 8000.');
    } else {
      addMessage('assistant', `❌ Error: ${e.message}`);
    }
  } finally {
    isSending = false;
    if (sendBtn) sendBtn.disabled = false;
    input?.focus();
  }
}

function clearChat() {
  const area = document.getElementById('messagesArea');
  if (area) area.innerHTML = '';
  chatSessionId = null;
  messagesData = [];
  showToast('Chat cleared', 'info', 2000);
}

async function switchModel(modelName) {
  selectedModel = modelName;
  localStorage.setItem('jyotish_model', selectedModel);
  showToast(`Model selected: ${modelName.split('/')[1]}`, 'success');
}

async function loadModels() {
  const select = document.getElementById('modelSelect');
  if (!select) return;

  try {
    const resp = await fetch('/api/v1/chat/models');
    if (!resp.ok) throw new Error(`Could not load models (${resp.status})`);
    const data = await resp.json();
    select.replaceChildren(...data.models.map((model) => {
      const option = document.createElement('option');
      option.value = model;
      option.textContent = model;
      return option;
    }));
    if (!data.models.includes(selectedModel)) selectedModel = data.current;
    select.value = selectedModel;
  } catch (e) {
    console.error('Could not load chat models:', e);
    showToast('Could not load available AI models', 'error');
  }
}
