let sessionId = generateSessionId();
let selectedSymptoms = new Set();
let allSymptoms = {};
let chatHistory = [];
let pendingChoice = null;

document.addEventListener('DOMContentLoaded', () => {
    loadSymptoms();
    restoreTheme();
    autoGrowInput();
    attachComposerHelpers();
});

function attachComposerHelpers() {
    const input = document.getElementById('userInput');
    input.addEventListener('input', autoGrowInput);
    input.addEventListener('keydown', event => {
        if (event.key === 'Enter' && !event.shiftKey) {
            event.preventDefault();
            sendMessage();
        }
    });
}

function generateSessionId() {
    return `session_${Date.now()}_${Math.random().toString(36).slice(2, 10)}`;
}

function toggleTheme() {
    document.body.classList.toggle('dark-mode');
    localStorage.setItem('theme', document.body.classList.contains('dark-mode') ? 'dark' : 'light');
    updateThemeButton();
}

function restoreTheme() {
    if (localStorage.getItem('theme') === 'dark') {
        document.body.classList.add('dark-mode');
    }
    updateThemeButton();
}

function updateThemeButton() {
    const btn = document.getElementById('themeToggle');
    const isDark = document.body.classList.contains('dark-mode');
    btn.textContent = isDark ? 'L' : 'D';
    btn.setAttribute('title', isDark ? 'Switch to light mode' : 'Switch to dark mode');
}

function handleKeyPress(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
}

function sendMessage() {
    const input = document.getElementById('userInput');
    const message = input.value.trim();
    if (!message) return;

    const normalized = message.toLowerCase();

    if (pendingChoice === 'detection-options') {
        if (normalized === '1' || normalized.includes('analyze') || normalized.includes('diagnose')) {
            addMessage(message, 'user');
            chatHistory.push({ role: 'user', content: message });
            input.value = '';
            autoGrowInput();
            requestDiagnosisFromChat();
            return;
        }

        if (normalized === '3' || normalized.includes('browse') || normalized.includes('list')) {
            addMessage(message, 'user');
            chatHistory.push({ role: 'user', content: message });
            input.value = '';
            autoGrowInput();
            pendingChoice = null;
            showSymptomsList();
            return;
        }

        if (normalized === '2' || normalized.includes('add more')) {
            pendingChoice = null;
        }
    }

    addMessage(message, 'user');
    chatHistory.push({ role: 'user', content: message });
    input.value = '';
    autoGrowInput();
    showLoading();

    fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            message,
            session_id: sessionId,
            type: 'text'
        })
    })
        .then(response => response.json())
        .then(data => {
            removeLoading();
            if (data.success) {
                const reply = data.response || data.message || 'I am ready to help.';
                addMessage(reply, 'assistant');
                chatHistory.push({ role: 'assistant', content: reply });
                updateGuidedActionsFromReply(reply);
            } else {
                addMessage(data.error || 'Something went wrong. Please try again.', 'assistant');
            }
        })
        .catch(error => {
            removeLoading();
            addMessage('I could not reach the diagnosis service. Please try again.', 'assistant');
            console.error('Error:', error);
        });
}

function requestDiagnosisFromChat() {
    pendingChoice = null;
    showLoading();

    fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            message: 'diagnose',
            session_id: sessionId,
            type: 'diagnose'
        })
    })
        .then(response => response.json())
        .then(data => {
            removeLoading();
            if (data.success) {
                const reply = data.response || 'Diagnosis complete.';
                addMessage(reply, 'assistant');
                chatHistory.push({ role: 'assistant', content: reply });
                showSuggestions([
                    { label: 'Pick symptoms', onClick: () => showSymptomsList() },
                    { label: 'Start new check', onClick: () => clearChat() }
                ]);
            } else {
                addMessage(data.error || 'I could not run a diagnosis right now.', 'assistant');
            }
        })
        .catch(error => {
            removeLoading();
            addMessage('I could not run diagnosis due to a network issue.', 'assistant');
            console.error('Error:', error);
        });
}

function updateGuidedActionsFromReply(reply) {
    const text = String(reply || '').toLowerCase();

    if (text.includes('would you like me to:') || text.includes('would you like to:')) {
        pendingChoice = 'detection-options';
        showSuggestions([
            { label: '1) Analyze now', onClick: () => requestDiagnosisFromChat() },
            { label: '2) Add more symptoms', onClick: () => {
                pendingChoice = null;
                const input = document.getElementById('userInput');
                input.focus();
                input.placeholder = 'Add more symptoms (e.g., rough idle, warning lights)...';
            } },
            { label: '3) Browse symptom list', onClick: () => showSymptomsList() }
        ]);
        return;
    }

    pendingChoice = null;
    showSuggestions([
        { label: 'Pick symptoms', onClick: () => showSymptomsList() },
        { label: 'Diagnose selected', onClick: () => confirmSymptomSelection() },
        { label: 'Reset chat', onClick: () => clearChat() }
    ]);
}

function addMessage(content, sender, allowHtml = false) {
    const feed = document.getElementById('chatMessages');
    const messageElement = document.createElement('div');
    messageElement.className = `message ${sender === 'user' ? 'user' : 'assistant'}`;

    const bubble = document.createElement('div');
    bubble.className = 'bubble';
    bubble.innerHTML = allowHtml ? content : renderFormattedMessage(content);

    messageElement.appendChild(bubble);
    feed.appendChild(messageElement);
    autoScroll();
}

function addDiagnosisCard(diagnosis) {
    const confidence = Math.max(0, Math.min(100, Number(diagnosis.confidence || 0) * 100));
    const rankedFaults = Array.isArray(diagnosis.ranked_faults) ? diagnosis.ranked_faults.slice(1, 4) : [];
    const solutions = String(diagnosis.solutions || '').split('\n').filter(Boolean);

    let html = `
        <div class="diagnosis-card">
            <h3>${escapeHtml(diagnosis.predicted_fault || 'Unknown fault')}</h3>
            <div class="muted">Confidence ${confidence.toFixed(1)}%</div>
            <div class="confidence-bar"><span style="width:${confidence}%"></span></div>
            <div class="muted">Possible causes and fixes</div>
            <div>
                ${solutions.map(line => `<p>${escapeHtml(line)}</p>`).join('')}
            </div>
    `;

    if (rankedFaults.length) {
        html += '<div class="muted" style="margin-top:12px;">Other possible faults</div><ul>';
        rankedFaults.forEach(fault => {
            const prob = (Number(fault.probability || 0) * 100).toFixed(1);
            html += `<li>${escapeHtml(fault.fault)} - ${prob}%</li>`;
        });
        html += '</ul>';
    }

    html += '</div>';
    addMessage(html, 'assistant', true);
    chatHistory.push({ role: 'assistant', content: `Diagnosis: ${diagnosis.predicted_fault || 'Unknown fault'}` });
}

function processResponse(data) {
    if (data.diagnosis) {
        addDiagnosisCard(data.diagnosis);
        return;
    }

    if (data.response || data.message) {
        addMessage(data.response || data.message, 'assistant');
        chatHistory.push({ role: 'assistant', content: data.response || data.message });
        return;
    }

    if (data.error) {
        addMessage(data.error, 'assistant');
    }
}

function showSymptomsList() {
    document.getElementById('symptomModal').classList.add('show');
    loadSymptomsList();
}

function loadSymptoms() {
    fetch('/api/symptoms')
        .then(response => response.json())
        .then(data => {
            allSymptoms = data.symptoms || {};
            showSuggestions([
                'Engine noise',
                'Poor acceleration',
                'Brake noise'
            ]);
        })
        .catch(error => console.error('Error loading symptoms:', error));
}

function loadSymptomsList() {
    const symptomsList = document.getElementById('symptomsList');
    symptomsList.innerHTML = '';

    Object.entries(allSymptoms).forEach(([key, name]) => {
        const item = document.createElement('label');
        item.className = 'symptom-item';
        item.innerHTML = `
            <input type="checkbox" value="${key}" ${selectedSymptoms.has(key) ? 'checked' : ''} onchange="updateSymptomSelection(this)">
            <span>${escapeHtml(name)}</span>
        `;
        symptomsList.appendChild(item);
    });
}

function filterSymptoms() {
    const searchTerm = document.getElementById('symptomSearch').value.toLowerCase();
    document.querySelectorAll('.symptom-item').forEach(item => {
        item.style.display = item.textContent.toLowerCase().includes(searchTerm) ? 'flex' : 'none';
    });
}

function updateSymptomSelection(checkbox) {
    if (checkbox.checked) {
        selectedSymptoms.add(checkbox.value);
    } else {
        selectedSymptoms.delete(checkbox.value);
    }
}

function confirmSymptomSelection() {
    if (selectedSymptoms.size === 0) {
        addMessage('Please select at least one symptom.', 'assistant');
        return;
    }

    const selectedNames = Array.from(selectedSymptoms).map(key => allSymptoms[key]).join(', ');
    addMessage(`Selected symptoms: ${selectedNames}`, 'user');
    chatHistory.push({ role: 'user', content: `Selected symptoms: ${selectedNames}` });
    closeSymptomModal();
    showLoading();

    fetch('/api/diagnose', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            symptoms: Array.from(selectedSymptoms),
            session_id: sessionId
        })
    })
        .then(response => response.json())
        .then(data => {
            removeLoading();
            if (data.success && data.diagnosis) {
                addMessage(`I analyzed ${data.selected_symptoms.join(', ') || 'the selected symptoms'}.`, 'assistant');
                addDiagnosisCard(data.diagnosis);
            } else {
                addMessage(data.error || 'I could not diagnose those symptoms.', 'assistant');
            }
        })
        .catch(error => {
            removeLoading();
            addMessage('I could not process the diagnosis right now.', 'assistant');
            console.error('Error:', error);
        });
}

function closeSymptomModal() {
    document.getElementById('symptomModal').classList.remove('show');
    document.getElementById('symptomSearch').value = '';
    loadSymptomsList();
}

function startDiagnosis() {
    showSymptomsList();
}

function showSuggestions(suggestions) {
    const suggestionsDiv = document.getElementById('suggestions');
    suggestionsDiv.innerHTML = '';

    suggestions.forEach(suggestion => {
        const button = document.createElement('button');
        button.className = 'chip';
        button.type = 'button';
        const label = typeof suggestion === 'string' ? suggestion : suggestion.label;
        button.textContent = label;
        button.onclick = () => {
            if (typeof suggestion === 'object' && typeof suggestion.onClick === 'function') {
                suggestion.onClick();
                return;
            }
            const input = document.getElementById('userInput');
            input.value = label;
            input.focus();
        };
        suggestionsDiv.appendChild(button);
    });
}

function autoGrowInput() {
    const input = document.getElementById('userInput');
    input.style.height = 'auto';
    input.style.height = `${Math.min(input.scrollHeight, 140)}px`;
}

function autoScroll() {
    const feed = document.getElementById('chatMessages');
    feed.scrollTop = feed.scrollHeight;
}

function showLoading() {
    removeLoading();
    const feed = document.getElementById('chatMessages');
    const element = document.createElement('div');
    element.className = 'message assistant';
    element.id = 'loading-message';
    element.innerHTML = '<div class="bubble"><span class="loading"></span><span class="loading"></span><span class="loading"></span></div>';
    feed.appendChild(element);
    autoScroll();
}

function removeLoading() {
    const loading = document.getElementById('loading-message');
    if (loading) loading.remove();
}

function escapeHtml(text) {
    return String(text).replace(/[&<>"']/g, match => ({
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    }[match]));
}

function formatInlineText(text) {
    const escaped = escapeHtml(text);
    return escaped.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
}

function normalizeMessageText(text) {
    return String(text)
        .replace(/\r\n?/g, '\n')
        .split('\n')
        .map(line => line.trimEnd())
        .join('\n')
        .replace(/\n{3,}/g, '\n\n')
        .trim();
}

function renderFormattedMessage(content) {
    const text = normalizeMessageText(content);
    if (!text) {
        return '';
    }

    const lines = text.split('\n');
    let html = '';
    let inUl = false;
    let inOl = false;

    const closeLists = () => {
        if (inUl) {
            html += '</ul>';
            inUl = false;
        }
        if (inOl) {
            html += '</ol>';
            inOl = false;
        }
    };

    for (const rawLine of lines) {
        const line = rawLine.trim();

        if (!line) {
            closeLists();
            continue;
        }

        const bulletMatch = line.match(/^(?:[-•]|â€¢)\s+(.+)$/);
        if (bulletMatch) {
            if (inOl) {
                html += '</ol>';
                inOl = false;
            }
            if (!inUl) {
                html += '<ul>';
                inUl = true;
            }
            html += `<li>${formatInlineText(bulletMatch[1])}</li>`;
            continue;
        }

        const numberedMatch = line.match(/^\d+\.\s+(.+)$/);
        if (numberedMatch) {
            if (inUl) {
                html += '</ul>';
                inUl = false;
            }
            if (!inOl) {
                html += '<ol>';
                inOl = true;
            }
            html += `<li>${formatInlineText(numberedMatch[1])}</li>`;
            continue;
        }

        closeLists();
        html += `<p>${formatInlineText(line)}</p>`;
    }

    closeLists();
    return html;
}

function clearChat() {
    if (!confirm('Reset the conversation?')) return;

    selectedSymptoms.clear();
    chatHistory = [];
    sessionId = generateSessionId();

    document.getElementById('chatMessages').innerHTML = `
        <div class="message assistant">
            <div class="bubble">
                <p>Hi, I'm your car fault assistant.</p>
                <p>Describe the problem, or open the symptom list to diagnose faster.</p>
            </div>
        </div>
    `;

    showSuggestions([
        'Engine noise',
        'Overheating',
        'Transmission issues'
    ]);
}
