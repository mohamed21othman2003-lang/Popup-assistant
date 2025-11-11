/**
 * Assistant Popup Widget
 * Embeddable chatbot with RAG support
 */
(function() {
  'use strict';

  class AssistantWidget {
    constructor(config) {
      this.apiBase = config.apiBase;
      this.apiKey = config.apiKey;
      this.assistantId = config.assistantId;
      this.messages = [];
      this.isOpen = false;
      
      this.init();
    }

    init() {
      this.injectStyles();
      this.render();
      this.attachEvents();
    }

    injectStyles() {
      const style = document.createElement('style');
      style.textContent = `
        .aw-widget{position:fixed;bottom:20px;right:20px;z-index:99999;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif}
        .aw-btn{width:60px;height:60px;border-radius:50%;background:#3b82f6;border:none;color:#fff;cursor:pointer;box-shadow:0 4px 12px rgba(0,0,0,.15);font-size:24px;transition:transform .3s}
        .aw-btn:hover{transform:scale(1.1)}
        .aw-panel{position:fixed;bottom:100px;right:20px;width:380px;height:600px;max-height:calc(100vh - 140px);background:#fff;border-radius:12px;box-shadow:0 8px 32px rgba(0,0,0,.12);display:none;flex-direction:column}
        .aw-panel.open{display:flex;animation:slideUp .3s ease}
        @keyframes slideUp{from{opacity:0;transform:translateY(20px)}to{opacity:1;transform:translateY(0)}}
        .aw-header{padding:16px 20px;background:#3b82f6;color:#fff;border-radius:12px 12px 0 0;display:flex;justify-content:space-between;align-items:center}
        .aw-header h3{margin:0;font-size:18px}
        .aw-close{background:none;border:none;color:#fff;cursor:pointer;font-size:24px}
        .aw-messages{flex:1;overflow-y:auto;padding:20px;background:#fff}
        .aw-msg{margin-bottom:12px;display:flex}
        .aw-msg.user{justify-content:flex-end}
        .aw-bubble{max-width:80%;padding:10px 14px;border-radius:16px;font-size:15px}
        .aw-msg.user .aw-bubble{background:#3b82f6;color:#fff}
        .aw-msg.assistant .aw-bubble{background:#f3f4f6;color:#1f2937}
        .aw-footer{padding:16px;border-top:1px solid #e5e7eb}
        .aw-input-wrap{display:flex;gap:8px}
        .aw-input{flex:1;padding:10px 14px;border:1px solid #d1d5db;border-radius:20px;font-size:15px;outline:none}
        .aw-input:focus{border-color:#3b82f6}
        .aw-send{width:40px;height:40px;border-radius:50%;background:#3b82f6;border:none;color:#fff;cursor:pointer}
        .aw-loading{padding:10px;color:#6b7280}
      `;
      document.head.appendChild(style);
    }

    render() {
      const container = document.createElement('div');
      container.className = 'aw-widget';
      container.id = 'aw-root';
      container.innerHTML = `
        <button class="aw-btn" id="aw-toggle">💬</button>
        <div class="aw-panel" id="aw-panel">
          <div class="aw-header">
            <h3>Assistant</h3>
            <button class="aw-close" id="aw-close">×</button>
          </div>
          <div class="aw-messages" id="aw-messages">
            <div style="text-align:center;padding:40px 20px;color:#6b7280">
              <div style="font-size:48px;margin-bottom:16px">👋</div>
              <p>Hello! How can I help you?</p>
            </div>
          </div>
          <div class="aw-footer">
            <div class="aw-input-wrap">
              <input type="text" class="aw-input" id="aw-input" placeholder="Type your message...">
              <button class="aw-send" id="aw-send">▶</button>
            </div>
          </div>
        </div>
      `;
      document.body.appendChild(container);
    }

    attachEvents() {
      document.getElementById('aw-toggle').onclick = () => this.toggle();
      document.getElementById('aw-close').onclick = () => this.toggle();
      document.getElementById('aw-send').onclick = () => this.send();
      document.getElementById('aw-input').onkeypress = (e) => {
        if (e.key === 'Enter') this.send();
      };
    }

    toggle() {
      this.isOpen = !this.isOpen;
      const panel = document.getElementById('aw-panel');
      panel.classList.toggle('open', this.isOpen);
      if (this.isOpen) document.getElementById('aw-input').focus();
    }

    async send() {
      const input = document.getElementById('aw-input');
      const text = input.value.trim();
      if (!text) return;

      input.value = '';
      this.addMessage('user', text);

      try {
        const response = await fetch(`${this.apiBase}/chat`, {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({
            assistant_id: this.assistantId,
            messages: this.messages.map(m => ({role: m.role, content: m.content}))
          })
        });

        const data = await response.json();
        if (!response.ok) throw new Error(data.detail || 'Request failed');

        this.addMessage('assistant', data.answer);
      } catch (error) {
        console.error('Chat error:', error);
        this.addMessage('assistant', 'Sorry, an error occurred. Please try again.');
      }
    }

    addMessage(role, content) {
      this.messages.push({role, content});
      
      const messagesDiv = document.getElementById('aw-messages');
      const msgEl = document.createElement('div');
      msgEl.className = `aw-msg ${role}`;
      msgEl.innerHTML = `<div class="aw-bubble">${content}</div>`;
      messagesDiv.appendChild(msgEl);
      messagesDiv.scrollTop = messagesDiv.scrollHeight;
    }
  }

  // Global API
  window.AssistantWidget = {
    init(config) {
      if (!config.apiBase || !config.assistantId) {
        console.error('AssistantWidget: Missing required config (apiBase, assistantId)');
        return;
      }
      new AssistantWidget(config);
      console.log('AssistantWidget initialized:', config.assistantId);
    }
  };
})();

