// AI Orchestra Web Interface JavaScript

let currentMode = 'single';
let websocket = null;

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
    setupEventListeners();
    loadInitialData();
});

function initializeApp() {
    // Initialize WebSocket connection
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws`;
    
    websocket = new WebSocket(wsUrl);
    
    websocket.onopen = function(event) {
        console.log('WebSocket connected');
        addSystemMessage('Connected to AI Orchestra');
    };
    
    websocket.onmessage = function(event) {
        const data = JSON.parse(event.data);
        handleWebSocketMessage(data);
    };
    
    websocket.onclose = function(event) {
        console.log('WebSocket disconnected');
        addSystemMessage('Disconnected from server');
    };
    
    websocket.onerror = function(error) {
        console.error('WebSocket error:', error);
        addSystemMessage('Connection error occurred');
    };
}

function setupEventListeners() {
    // Mode switching
    document.getElementById('single-agent-btn').addEventListener('click', () => switchMode('single'));
    document.getElementById('multi-agent-btn').addEventListener('click', () => switchMode('multi'));
    
    // Auto-refresh status every 30 seconds
    setInterval(updateStatus, 30000);
}

function switchMode(mode) {
    currentMode = mode;
    
    // Update button states
    document.getElementById('single-agent-btn').classList.toggle('active', mode === 'single');
    document.getElementById('multi-agent-btn').classList.toggle('active', mode === 'multi');
    
    // Show/hide interfaces
    document.getElementById('single-agent-interface').style.display = mode === 'single' ? 'block' : 'none';
    document.getElementById('multi-agent-interface').style.display = mode === 'multi' ? 'block' : 'none';
    
    addSystemMessage(`Switched to ${mode === 'single' ? 'Single Agent' : 'Multi-Agent'} mode`);
}

async function loadInitialData() {
    await Promise.all([
        updateStatus(),
        loadAgents(),
        loadModels(),
        updateRateLimits()
    ]);
}

async function updateStatus() {
    try {
        const response = await fetch('/status');
        const data = await response.json();
        
        if (data.error) {
            updateStatusPanel('Error', 'offline');
            return;
        }
        
        updateStatusPanel(`${data.orchestra.active_agents} agents active`, 'online');
        updateRateLimits();
        
    } catch (error) {
        console.error('Failed to update status:', error);
        updateStatusPanel('Connection Error', 'offline');
    }
}

function updateStatusPanel(text, status) {
    const panel = document.getElementById('status-panel');
    const statusClass = status === 'online' ? 'status-online' : 'status-offline';
    
    panel.innerHTML = `
        <div class="d-flex align-items-center">
            <span class="status-indicator ${statusClass}"></span>
            <small>${text}</small>
        </div>
    `;
}

async function loadAgents() {
    try {
        const response = await fetch('/agents');
        const data = await response.json();
        
        if (data.error) {
            document.getElementById('agents-panel').innerHTML = '<small class="text-danger">Failed to load agents</small>';
            return;
        }
        
        updateAgentsPanel(data.agents);
        populateAgentSelectors(data.agents);
        
    } catch (error) {
        console.error('Failed to load agents:', error);
        document.getElementById('agents-panel').innerHTML = '<small class="text-danger">Connection error</small>';
    }
}

function updateAgentsPanel(agents) {
    const panel = document.getElementById('agents-panel');
    
    if (Object.keys(agents).length === 0) {
        panel.innerHTML = '<small class="text-muted">No agents available</small>';
        return;
    }
    
    let html = '';
    for (const [name, agent] of Object.entries(agents)) {
        html += `
            <div class="d-flex justify-content-between align-items-center mb-2">
                <div>
                    <small class="fw-bold">${agent.name}</small><br>
                    <small class="text-muted">${agent.role}</small>
                </div>
                <span class="status-indicator status-online"></span>
            </div>
        `;
    }
    
    panel.innerHTML = html;
}

function populateAgentSelectors(agents) {
    // Single agent selector
    const select = document.getElementById('agent-select');
    select.innerHTML = '<option value="">Auto-select Agent</option>';
    
    for (const [name, agent] of Object.entries(agents)) {
        const option = document.createElement('option');
        option.value = name;
        option.textContent = `${agent.name} (${agent.role})`;
        select.appendChild(option);
    }
    
    // Multi-agent checkboxes
    const checkboxContainer = document.getElementById('agent-checkboxes');
    checkboxContainer.innerHTML = '';
    
    for (const [name, agent] of Object.entries(agents)) {
        const div = document.createElement('div');
        div.className = 'form-check';
        div.innerHTML = `
            <input class="form-check-input" type="checkbox" value="${name}" id="agent-${name}">
            <label class="form-check-label" for="agent-${name}">
                ${agent.name}
            </label>
        `;
        checkboxContainer.appendChild(div);
    }
}

async function loadModels() {
    try {
        const response = await fetch('/models');
        const data = await response.json();
        
        if (data.error) {
            document.getElementById('models-panel').innerHTML = '<small class="text-danger">Failed to load models</small>';
            return;
        }
        
        updateModelsPanel(data.models);
        
    } catch (error) {
        console.error('Failed to load models:', error);
        document.getElementById('models-panel').innerHTML = '<small class="text-danger">Connection error</small>';
    }
}

function updateModelsPanel(models) {
    const panel = document.getElementById('models-panel');
    
    if (models.length === 0) {
        panel.innerHTML = '<small class="text-muted">No models available</small>';
        return;
    }
    
    let html = '';
    models.forEach(model => {
        html += `
            <div class="d-flex justify-content-between align-items-center mb-1">
                <small>${model}</small>
                <span class="status-indicator status-online"></span>
            </div>
        `;
    });
    
    panel.innerHTML = html;
}

async function updateRateLimits() {
    try {
        const response = await fetch('/status');
        const data = await response.json();
        
        if (data.error || !data.rate_limits) {
            return;
        }
        
        updateRateLimitsPanel(data.rate_limits);
        
    } catch (error) {
        console.error('Failed to update rate limits:', error);
    }
}

function updateRateLimitsPanel(rateLimits) {
    const panel = document.getElementById('rate-limits-panel');
    
    let html = '';
    for (const [provider, limits] of Object.entries(rateLimits)) {
        const percentage = (limits.current_requests / limits.max_requests) * 100;
        const progressClass = percentage > 90 ? 'bg-danger' : percentage > 70 ? 'bg-warning' : 'bg-success';
        
        html += `
            <div class="mb-3">
                <div class="d-flex justify-content-between">
                    <small class="fw-bold">${provider}</small>
                    <small>${limits.remaining}/${limits.max_requests}</small>
                </div>
                <div class="progress progress-custom mt-1">
                    <div class="progress-bar ${progressClass}" 
                         style="width: ${percentage}%"></div>
                </div>
            </div>
        `;
    }
    
    panel.innerHTML = html;
}

function handleEnter(event) {
    if (event.key === 'Enter') {
        sendMessage();
    }
}

function handleMultiEnter(event) {
    if (event.key === 'Enter') {
        sendMultiAgentMessage();
    }
}

async function sendMessage() {
    const input = document.getElementById('message-input');
    const message = input.value.trim();
    
    if (!message) return;
    
    const agentType = document.getElementById('agent-select').value || null;
    
    // Add user message to chat
    addUserMessage(message);
    input.value = '';
    
    // Show loading
    const loadingId = addLoadingMessage();
    
    try {
        const response = await fetch('/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                message: message,
                agent_type: agentType
            })
        });
        
        const data = await response.json();
        
        // Remove loading message
        removeMessage(loadingId);
        
        if (data.error) {
            addErrorMessage(data.error);
        } else {
            addAssistantMessage(data.response, agentType || 'auto');
        }
        
    } catch (error) {
        removeMessage(loadingId);
        addErrorMessage('Failed to send message: ' + error.message);
    }
}

async function sendMultiAgentMessage() {
    const input = document.getElementById('multi-message-input');
    const message = input.value.trim();
    
    if (!message) return;
    
    // Get selected agents
    const checkboxes = document.querySelectorAll('#agent-checkboxes input[type="checkbox"]:checked');
    const selectedAgents = Array.from(checkboxes).map(cb => cb.value);
    
    if (selectedAgents.length === 0) {
        addErrorMessage('Please select at least one agent for collaboration');
        return;
    }
    
    // Add user message to chat
    addUserMessage(message);
    input.value = '';
    
    // Show loading
    const loadingId = addLoadingMessage();
    
    try {
        const response = await fetch('/multi-agent', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                task: message,
                agents: selectedAgents
            })
        });
        
        const data = await response.json();
        
        // Remove loading message
        removeMessage(loadingId);
        
        if (data.error) {
            addErrorMessage(data.error);
        } else {
            addMultiAgentResponse(data.responses);
        }
        
    } catch (error) {
        removeMessage(loadingId);
        addErrorMessage('Failed to send message: ' + error.message);
    }
}

function addUserMessage(text) {
    const messagesContainer = document.getElementById('chat-messages');
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message user-message fade-in';
    messageDiv.innerHTML = `<i class="fas fa-user"></i> ${text}`;
    messagesContainer.appendChild(messageDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function addAssistantMessage(text, agent) {
    const messagesContainer = document.getElementById('chat-messages');
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message assistant-message fade-in';
    messageDiv.innerHTML = `
        <div class="agent-tag">${agent}</div>
        <div>${text}</div>
    `;
    messagesContainer.appendChild(messageDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function addMultiAgentResponse(responses) {
    for (const [agent, response] of Object.entries(responses)) {
        const messagesContainer = document.getElementById('chat-messages');
        const messageDiv = document.createElement('div');
        messageDiv.className = 'message multi-agent-response fade-in';
        messageDiv.innerHTML = `
            <div class="agent-tag">${agent}</div>
            <div>${response}</div>
        `;
        messagesContainer.appendChild(messageDiv);
    }
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function addSystemMessage(text) {
    const messagesContainer = document.getElementById('chat-messages');
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message system-message fade-in';
    messageDiv.innerHTML = `<i class="fas fa-info-circle"></i> ${text}`;
    messagesContainer.appendChild(messageDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function addErrorMessage(text) {
    const messagesContainer = document.getElementById('chat-messages');
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message system-message fade-in';
    messageDiv.style.background = '#f8d7da';
    messageDiv.style.borderColor = '#f5c6cb';
    messageDiv.style.color = '#721c24';
    messageDiv.innerHTML = `<i class="fas fa-exclamation-triangle"></i> ${text}`;
    messagesContainer.appendChild(messageDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function addLoadingMessage() {
    const messagesContainer = document.getElementById('chat-messages');
    const messageDiv = document.createElement('div');
    const messageId = 'loading-' + Date.now();
    messageDiv.id = messageId;
    messageDiv.className = 'message assistant-message fade-in';
    messageDiv.innerHTML = `
        <div class="d-flex align-items-center">
            <div class="loading-spinner me-2"></div>
            <span>Thinking...</span>
        </div>
    `;
    messagesContainer.appendChild(messageDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
    return messageId;
}

function removeMessage(messageId) {
    const message = document.getElementById(messageId);
    if (message) {
        message.remove();
    }
}

function handleWebSocketMessage(data) {
    if (data.type === 'response') {
        addAssistantMessage(data.content, 'websocket');
    } else if (data.type === 'status') {
        // Handle status updates
        console.log('Status update:', data.content);
    }
}