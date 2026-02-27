// ─── DOM Elements ──────────────────────────────────────────────────────
const configPanel = document.getElementById('configPanel');
const configForm = document.getElementById('configForm');
const configError = document.getElementById('configError');
const urlInput = document.getElementById('urlInput');
const apiKeyInput = document.getElementById('apiKeyInput');
const configBtn = document.getElementById('configBtn');
const configBtnText = document.getElementById('configBtnText');
const configSpinner = document.getElementById('configSpinner');

const chatMessages = document.getElementById('chatMessages');
const chatInput = document.getElementById('chatInput');
const chatInputWrapper = document.getElementById('chatInputWrapper');
const sendBtn = document.getElementById('sendBtn');
const typingIndicator = document.getElementById('typingIndicator');
const welcomeMsg = document.getElementById('welcomeMsg');

const statusBadge = document.getElementById('statusBadge');
const statusDot = document.getElementById('statusDot');
const statusText = document.getElementById('statusText');
const reconfigBtn = document.getElementById('reconfigBtn');

let isReady = false;
let isSending = false;

// ─── Status ────────────────────────────────────────────────────────────
function setStatus(state, label) {
    statusBadge.className = 'status-badge ' + state;
    statusText.textContent = label;
}

// ─── Config ────────────────────────────────────────────────────────────
configForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const url = urlInput.value.trim();
    const apiKey = apiKeyInput.value.trim();

    if (!url || !apiKey) return;

    configBtn.disabled = true;
    configBtnText.textContent = 'Initializing...';
    configSpinner.style.display = 'inline-block';
    configError.classList.remove('visible');
    setStatus('loading', 'Loading');

    try {
        const res = await fetch('/api/configure', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ url, api_key: apiKey })
        });
        const data = await res.json();

        if (!res.ok) {
            throw new Error(data.error || 'Configuration failed');
        }

        isReady = true;
        configPanel.style.display = 'none';
        reconfigBtn.style.display = 'inline-flex';
        chatInputWrapper.classList.remove('disabled');
        chatInput.disabled = false;
        sendBtn.disabled = false;
        chatInput.focus();
        setStatus('online', 'Online');

        addBotMessage(`✅ **Ready!** Crawled ${data.segments} segments from the provided URL. Ask me anything about the content!`);
    } catch (err) {
        configError.textContent = '⚠️ ' + err.message;
        configError.classList.add('visible');
        setStatus('offline', 'Offline');
    } finally {
        configBtn.disabled = false;
        configBtnText.textContent = 'Start Chatbot';
        configSpinner.style.display = 'none';
    }
});

// ─── Reconfigure ───────────────────────────────────────────────────────
reconfigBtn.addEventListener('click', () => {
    configPanel.style.display = 'block';
    reconfigBtn.style.display = 'none';
    isReady = false;
    chatInputWrapper.classList.add('disabled');
    chatInput.disabled = true;
    sendBtn.disabled = true;
    setStatus('offline', 'Offline');
});

// ─── Chat ──────────────────────────────────────────────────────────────
async function sendMessage() {
    if (isSending || !isReady) return;
    const text = chatInput.value.trim();
    if (!text) return;

    chatInput.value = '';
    chatInput.style.height = 'auto';
    addUserMessage(text);

    isSending = true;
    sendBtn.disabled = true;
    typingIndicator.classList.add('visible');
    scrollToBottom();

    try {
        const res = await fetch('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: text })
        });
        const data = await res.json();

        typingIndicator.classList.remove('visible');

        if (!res.ok) {
            addBotMessage('❌ ' + (data.error || 'Something went wrong.'));
        } else {
            addBotMessage(data.answer, data.sources, data.time);
        }
    } catch (err) {
        typingIndicator.classList.remove('visible');
        addBotMessage('❌ Network error. Please try again.');
    } finally {
        isSending = false;
        sendBtn.disabled = false;
        chatInput.focus();
    }
}

sendBtn.addEventListener('click', sendMessage);

chatInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});

// Auto-resize textarea
chatInput.addEventListener('input', () => {
    chatInput.style.height = 'auto';
    chatInput.style.height = Math.min(chatInput.scrollHeight, 120) + 'px';
});

// ─── Message Rendering ─────────────────────────────────────────────────
function addUserMessage(text) {
    if (welcomeMsg) welcomeMsg.remove();

    const time = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    const html = `
    <div class="message user">
      <div class="msg-avatar">👤</div>
      <div class="msg-content">
        <div class="msg-bubble">${escapeHtml(text)}</div>
        <div class="msg-meta">${time}</div>
      </div>
    </div>`;
    chatMessages.insertAdjacentHTML('beforeend', html);
    scrollToBottom();
}

function addBotMessage(text, sources, responseTime) {
    if (welcomeMsg) welcomeMsg.remove();

    const time = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    const formattedText = formatMarkdown(text);

    let sourcesHtml = '';
    if (sources && sources.length > 0) {
        const id = 'src-' + Date.now();
        let items = sources.map(s =>
            `<div class="source-item"><span class="source-score">Score: ${s.score}</span> — ${escapeHtml(s.text)}</div>`
        ).join('');

        sourcesHtml = `
      <div class="msg-sources">
        <button class="sources-toggle" onclick="toggleSources('${id}')">📄 View Sources ▸</button>
        <div class="sources-list" id="${id}">${items}</div>
      </div>`;
    }

    const metaTime = responseTime ? `${time} · ${responseTime}s` : time;

    const html = `
    <div class="message bot">
      <div class="msg-avatar">🤖</div>
      <div class="msg-content">
        <div class="msg-bubble">${formattedText}</div>
        ${sourcesHtml}
        <div class="msg-meta">${metaTime}</div>
      </div>
    </div>`;
    chatMessages.insertAdjacentHTML('beforeend', html);
    scrollToBottom();
}

// ─── Helpers ───────────────────────────────────────────────────────────
function escapeHtml(str) {
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
}

function formatMarkdown(text) {
    // Basic markdown: bold, italic, code
    let html = escapeHtml(text);
    html = html.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    html = html.replace(/\*(.*?)\*/g, '<em>$1</em>');
    html = html.replace(/`(.*?)`/g, '<code style="background:rgba(108,92,231,0.15);padding:2px 6px;border-radius:4px;font-size:0.84em">$1</code>');
    html = html.replace(/\n/g, '<br>');
    return html;
}

function toggleSources(id) {
    const el = document.getElementById(id);
    el.classList.toggle('visible');
    const btn = el.previousElementSibling;
    btn.textContent = el.classList.contains('visible') ? '📄 Hide Sources ▾' : '📄 View Sources ▸';
}

function scrollToBottom() {
    requestAnimationFrame(() => {
        chatMessages.scrollTop = chatMessages.scrollHeight;
    });
}
