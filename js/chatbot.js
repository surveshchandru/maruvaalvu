/**
 * Maruvaalvu AI Chatbot Widget
 * Addiction Recovery Support Chatbot
 * Version: 1.0
 */

class MaruvvuChat {
  constructor() {
    this.conversationId = this.generateConversationId();
    this.isOpen = false;
    this.isLoading = false;
    this.messages = [];
    this.storageKey = `maruvaalvu_chat_${this.conversationId}`;
    this.progress = 0; // For progress bar
    this.totalStages = 7; // 1 initial + 6 questions (can be dynamic)
    this.presetAddiction = null; // Track specialized addiction mode
    this.init();
  }

  generateConversationId() {
    return `chat_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
  }

  async init() {
    // Wait for DOM to be ready
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', () => this.createWidget());
    } else {
      this.createWidget();
    }
  }

  createWidget() {
    // Create chatbot container HTML
    const container = document.createElement('div');
    container.className = 'chatbot-container';
    container.innerHTML = `
      <!-- Chat Window (Placed first to enable CSS sibling selectors) -->
      <div class="chatbot-window" id="chatbot-window" aria-label="Chatbot window" tabindex="-1">
        <!-- Header -->
        <div class="chatbot-header">
          <div style="display: flex; align-items: center; width: 100%; justify-content: space-between;">
            <div>
              <h2 id="chatbot-header-title">Maruvaalvu AI</h2>
              <div class="chatbot-header-subtitle" id="chatbot-header-subtitle">Addiction Recovery Support</div>
            </div>
            <button class="chatbot-close" id="chatbot-close" aria-label="Close chatbot">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <line x1="18" y1="6" x2="6" y2="18"></line>
                <line x1="6" y1="6" x2="18" y2="18"></line>
              </svg>
            </button>
          </div>
          <div class="chatbot-progress-bar" aria-label="Conversation progress">
            <div class="chatbot-progress" id="chatbot-progress" style="width:0%"></div>
          </div>
        </div>

        <!-- Messages Area -->
        <div class="chatbot-messages" id="chatbot-messages" aria-live="polite"></div>
        <div class="chatbot-quick-replies" id="chatbot-quick-replies" aria-label="Quick reply suggestions"></div>

        <!-- Input Area -->
        <div class="chatbot-input-area">
          <div class="chatbot-input-wrapper">
            <textarea 
              class="chatbot-input" 
              id="chatbot-input" 
              placeholder="Type your message..."
              rows="1"
              aria-label="Type your message"
            ></textarea>
          </div>
          <button class="chatbot-send" id="chatbot-send" aria-label="Send message">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor">
              <defs>
                <linearGradient id="sendGradient" x1="0%" y1="0%" x2="100%" y2="100%">
                  <stop offset="0%" style="stop-color:#ffff;stop-opacity:1" />
                  <stop offset="100%" style="stop-color:#fff;stop-opacity:0.9" />
                </linearGradient>
              </defs>
              <!-- Paper plane/send icon with more detail -->
              <path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z" fill="white"/>
              <!-- Accent lines -->
              <path d="M2 10h12" stroke="rgba(255,255,255,0.3)" stroke-width="0.5" fill="none"/>
              <path d="M2 14h8" stroke="rgba(255,255,255,0.3)" stroke-width="0.5" fill="none"/>
            </svg>
          </button>
        </div>
        <div class="chatbot-resize-handle" id="chatbot-resize-handle" title="Resize"></div>
      </div>

      <!-- Toggle Button Container (Placed second) -->
      <div class="chatbot-toggle-container" id="chatbot-toggle-container">
        <!-- Ripple Effects -->
        <div class="chatbot-toggle-ripple"></div>
        <div class="chatbot-toggle-ripple delay-1"></div>
        
        <!-- Online Status Dot -->
        <div class="chatbot-toggle-online-dot"></div>
        
        <!-- Tooltip -->
        <div class="chatbot-toggle-tooltip" id="chatbot-toggle-tooltip">
          <span class="tooltip-sparkle">✨</span>
          <span>Chat with Maruvaalvu AI</span>
        </div>

        <button class="chatbot-toggle" id="chatbot-toggle" title="Open Maruvaalvu AI Chat" aria-label="Open Maruvaalvu AI Chat">
          <div class="chatbot-toggle-inner">
            <!-- Icon 1: Dual-tone Premium Speech Bubble -->
            <svg class="icon-chat" width="32" height="32" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M21 11.5C21 15.6421 17.1944 19 12.5 19C11.1641 19 9.9048 18.7042 8.78453 18.1754L3 20L4.8728 14.8872C4.3122 13.8821 4 12.7297 4 11.5C4 7.35786 7.80558 4 12.5 4C17.1944 4 21 7.35786 21 11.5Z" fill="url(#chatBubbleGrad)" stroke="white" stroke-width="2" stroke-linejoin="round"/>
              <path class="chat-sparkle" d="M12 7.5C12 7.5 12.5 9 13.5 9.5C12.5 10 12 11.5 12 11.5C12 11.5 11.5 10 10.5 9.5C11.5 9 12 7.5 12 7.5Z" fill="url(#sparkleGrad)" stroke="none"/>
              <circle cx="8" cy="11.5" r="1.2" fill="white" opacity="0.8"/>
              <circle cx="12" cy="11.5" r="1.2" fill="white" opacity="0.8"/>
              <circle cx="16" cy="11.5" r="1.2" fill="white" opacity="0.8"/>
              <defs>
                <linearGradient id="chatBubbleGrad" x1="4" y1="4" x2="21" y2="19" gradientUnits="userSpaceOnUse">
                  <stop offset="0%" stop-color="rgba(255, 255, 255, 0.25)" />
                  <stop offset="100%" stop-color="rgba(255, 255, 255, 0.05)" />
                </linearGradient>
                <linearGradient id="sparkleGrad" x1="10.5" y1="7.5" x2="13.5" y2="11.5" gradientUnits="userSpaceOnUse">
                  <stop offset="0%" stop-color="#ffe600" />
                  <stop offset="100%" stop-color="#ff9900" />
                </linearGradient>
              </defs>
            </svg>
            <!-- Icon 2: Sleek Close Cross -->
            <svg class="icon-close" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
              <line x1="18" y1="6" x2="6" y2="18"></line>
              <line x1="6" y1="6" x2="18" y2="18"></line>
            </svg>
          </div>
        </button>
      </div>
    `;

    document.body.appendChild(container);
    this.attachEventListeners();
    this.makeDraggableAndResizable();
    this.loadInitialMessage();
  }

  attachEventListeners() {
    const toggle = document.getElementById('chatbot-toggle');
    const close = document.getElementById('chatbot-close');
    const send = document.getElementById('chatbot-send');
    const input = document.getElementById('chatbot-input');
    const window = document.getElementById('chatbot-window');

    // Toggle window open/close
    toggle.addEventListener('click', () => {
      if (this.isOpen) {
        this.closeWindow();
      } else {
        this.startGenericChat();
      }
    });
    close.addEventListener('click', () => this.closeWindow());

    // Send message on button click
    send.addEventListener('click', () => this.sendMessage());

    // Send message on Enter key (Shift+Enter for new line)
    input.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        this.sendMessage();
      }
    });

    // Auto-resize textarea
    input.addEventListener('input', () => {
      input.style.height = 'auto';
      input.style.height = Math.min(input.scrollHeight, 100) + 'px';
    });

    // Close window on Escape key
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && this.isOpen) {
        this.closeWindow();
      }
    });

    // Quick reply buttons
    const quickReplies = document.getElementById('chatbot-quick-replies');
    if (quickReplies) {
      quickReplies.addEventListener('click', (e) => {
        const button = e.target.closest('button');
        if (button && button.dataset.reply) {
          this.sendQuickReply(button.dataset.reply);
        }
      });
    }

    // Detect online/offline status
    window.addEventListener('online', () => {
      console.log('Connection restored');
    });
    window.addEventListener('offline', () => {
      this.showConnectionWarning();
    });
  }

  toggleWindow() {
    if (this.isOpen) {
      this.closeWindow();
    } else {
      this.openWindow();
    }
  }

  openWindow() {
    const window = document.getElementById('chatbot-window');
    const toggle = document.getElementById('chatbot-toggle');

    this.isOpen = true;
    window.classList.add('active');
    window.classList.add('opening');
    toggle.classList.add('active');

    // Focus input
    setTimeout(() => {
      document.getElementById('chatbot-input').focus();
    }, 300);

    // Remove animation class after animation completes
    setTimeout(() => {
      window.classList.remove('opening');
    }, 300);
  }

  closeWindow() {
    const window = document.getElementById('chatbot-window');
    const toggle = document.getElementById('chatbot-toggle');

    this.isOpen = false;
    window.classList.remove('active');
    toggle.classList.remove('active');
  }

  addMessage(content, type = 'bot') {
    const messagesContainer = document.getElementById('chatbot-messages');
    const messageElement = document.createElement('div');
    messageElement.className = `message ${type}`;

    // Add avatar
    const avatar = document.createElement('div');
    avatar.className = 'avatar';
    if (type === 'user') {
      avatar.innerHTML = '<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="4"/><path d="M4 20c0-2.2 3.6-4 8-4s8 1.8 8 4"/></svg>';
    } else {
      avatar.innerHTML = '<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#1f4788" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="4"/><path d="M4 20c0-2.2 3.6-4 8-4s8 1.8 8 4"/></svg>';
    }
    messageElement.appendChild(avatar);

    const contentElement = document.createElement('div');
    contentElement.className = 'message-content';
    // Handle bilingual content (object with 'en' and 'ta' keys)
    if (typeof content === 'object' && content.en && content.ta) {
      const bilingualText = `${content.en}\n\n---\n\n${content.ta}`;
      contentElement.innerHTML = this.formatMessage(bilingualText);
    } else if (typeof content === 'object') {
      // Fallback for other objects
      contentElement.innerHTML = this.formatMessage(JSON.stringify(content));
    } else {
      // Regular string content
      contentElement.innerHTML = this.formatMessage(content);
    }
    messageElement.appendChild(contentElement);
    messagesContainer.appendChild(messageElement);

    // Scroll handling: if it's an AI message, scroll to reveal the top of it first; if it's a user message, scroll to the bottom.
    setTimeout(() => {
      if (type === 'bot' && messageElement.offsetTop) {
        messagesContainer.scrollTo({
          top: messageElement.offsetTop - 12,
          behavior: 'smooth'
        });
      } else {
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
      }
    }, 50);

    return messageElement;
  }

  formatMessage(content) {
    // Convert line breaks
    let formatted = content
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/\n/g, '<br>');

    // Add emphasis for important parts (text between *)
    formatted = formatted.replace(/\*(.+?)\*/g, '<strong>$1</strong>');

    // Add emphasis for headers (text followed by :)
    formatted = formatted.replace(/([^:\n]+):/g, '<strong>$1:</strong>');

    return formatted;
  }

  renderQuickReplies() {
    const quickReplies = document.getElementById('chatbot-quick-replies');
    if (!quickReplies) return;

    let suggestions = [
      'I want to quit drinking',
      'I need motivation',
      'I relapsed',
      'Tell me health effects'
    ];

    if (this.presetAddiction === 'alcohol') {
      suggestions = [
        'How does alcohol affect health?',
        'I want to stay sober today',
        'Help me handle cravings',
        'I need motivation'
      ];
    } else if (this.presetAddiction === 'smoking') {
      suggestions = [
        'How does smoking affect health?',
        'I want to quit smoking',
        'Help me manage cravings',
        'I need motivation'
      ];
    } else if (this.presetAddiction === 'substance') {
      suggestions = [
        'Cannabis / Ganja',
        'Heroin / Opioids',
        'Cocaine',
        'Crystal Meth',
        'Painkillers / Pills',
        'Inhalants / Solvents'
      ];
    }

    quickReplies.innerHTML = suggestions.map((text) => `
      <button type="button" data-reply="${text}">${text}</button>
    `).join('');
  }

  sendQuickReply(message) {
    const input = document.getElementById('chatbot-input');
    if (!input) return;
    input.value = message;
    this.sendMessage();
  }

  async loadInitialMessage() {
    try {
      let url = '/api/initial-message';
      if (this.presetAddiction) {
        url += `?addiction_type=${this.presetAddiction}`;
      }
      const response = await fetch(url);
      const data = await response.json();

      if (data.success) {
        this.addMessage(data.message, 'bot');
        this.messages.push({
          role: 'assistant',
          content: data.message
        });
        this.renderQuickReplies();
      }
    } catch (error) {
      console.error('Error loading initial message:', error);
      this.addMessage(
        {
          en: 'Hello! I\'m Maruvaalvu AI, your support companion on the path to addiction recovery.',
          ta: 'வணக்கம்! நான் மறுவாழ்வு AI, உங்கள் சார்பு மீட்சி தோழி.'
        },
        'bot'
      );
      this.renderQuickReplies();
    }
  }

  async sendMessage() {
    const input = document.getElementById('chatbot-input');
    const message = input.value.trim();

    if (!message || this.isLoading) {
      return;
    }

    // Add user message
    this.addMessage(message, 'user');
    this.messages.push({
      role: 'user',
      content: message
    });
    // Save to local storage
    this.saveChatHistory();

    // Clear input
    input.value = '';
    input.style.height = 'auto';

    // Show loading indicator
    this.addLoadingIndicator();
    this.isLoading = true;
    document.getElementById('chatbot-send').disabled = true;

    try {
      const body = {
        message: message,
        conversation_id: this.conversationId
      };
      if (this.presetAddiction) {
        body.addiction_type = this.presetAddiction;
      }

      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(body)
      });

      const data = await response.json();

      // Remove loading indicator
      const loadingElement = document.querySelector('.message.loading');
      if (loadingElement) {
        loadingElement.remove();
      }

      if (data.success) {
        this.addMessage(data.message, 'bot');
        this.messages.push({
          role: 'assistant',
          content: data.message
        });
        // Save to local storage
        this.saveChatHistory();
        // Update progress bar if stage info is available
        if (data.stage) {
          this.updateProgressBar(data.stage);
        }
        this.renderQuickReplies();
      } else {
        const errorMsg = data.message || 'I apologize, but I encountered an error. Please try again.';
        this.addMessage(errorMsg, 'bot');
      }
    } catch (error) {
      console.error('Error sending message:', error);

      // Remove loading indicator
      const loadingElement = document.querySelector('.message.loading');
      if (loadingElement) {
        loadingElement.remove();
      }

      this.addMessage(
        {
          en: 'I\'m sorry, I\'m having trouble connecting right now. Please check your internet connection and try again.',
          ta: 'வருந்தக்குறைவாக, நான் இப்போது இணைக்க சிரமம் கொண்டிருக்கிறேன். தயவுசெய்து உங்கள் இணைய இணைப்பை சரிபார்க்கவும் மற்றும் மீண்டும் முயற்சி செய்யவும்.'
        },
        'bot'
      );
    } finally {
      this.isLoading = false;
      document.getElementById('chatbot-send').disabled = false;
      input.focus();
    }
  }

  updateProgressBar(stage) {
    // Map stage to progress (customize as needed)
    const stageMap = {
      'initial': 0,
      'addiction_type': 1,
      'question_1': 2,
      'question_2': 3,
      'question_3': 4,
      'question_4': 5,
      'question_5': 6,
      'question_6': 7,
      'analysis': 8,
      'support': 9
    };
    let progress = stageMap[stage] || 0;
    let percent = Math.min((progress / 9) * 100, 100);
    const bar = document.getElementById('chatbot-progress');
    if (bar) bar.style.width = percent + '%';
  }

  makeDraggableAndResizable() {
    const windowEl = document.getElementById('chatbot-window');
    const handle = document.getElementById('chatbot-resize-handle');
    let isDragging = false, isResizing = false;
    let dragOffsetX = 0, dragOffsetY = 0, startW = 0, startH = 0, startX = 0, startY = 0;

    // Drag
    windowEl.addEventListener('mousedown', (e) => {
      if (e.target === handle) return;
      isDragging = true;
      windowEl.classList.add('draggable');
      dragOffsetX = e.clientX - windowEl.getBoundingClientRect().left;
      dragOffsetY = e.clientY - windowEl.getBoundingClientRect().top;
      document.body.style.userSelect = 'none';
    });
    document.addEventListener('mousemove', (e) => {
      if (isDragging) {
        windowEl.style.left = (e.clientX - dragOffsetX) + 'px';
        windowEl.style.top = (e.clientY - dragOffsetY) + 'px';
        windowEl.style.right = 'auto';
        windowEl.style.bottom = 'auto';
        windowEl.style.position = 'fixed';
      }
      if (isResizing) {
        let newW = Math.max(320, startW + (e.clientX - startX));
        let newH = Math.max(400, startH + (e.clientY - startY));
        windowEl.style.width = newW + 'px';
        windowEl.style.height = newH + 'px';
      }
    });
    document.addEventListener('mouseup', () => {
      isDragging = false;
      isResizing = false;
      windowEl.classList.remove('draggable');
      windowEl.classList.remove('resizing');
      document.body.style.userSelect = '';
    });
    // Resize
    handle.addEventListener('mousedown', (e) => {
      isResizing = true;
      windowEl.classList.add('resizing');
      startW = windowEl.offsetWidth;
      startH = windowEl.offsetHeight;
      startX = e.clientX;
      startY = e.clientY;
      e.stopPropagation();
    });
  }

  addLoadingIndicator() {
    const messagesContainer = document.getElementById('chatbot-messages');
    const loadingElement = document.createElement('div');
    loadingElement.className = 'message loading';
    loadingElement.innerHTML = `
      <div class="loading-dots">
        <span></span>
        <span></span>
        <span></span>
      </div>
    `;
    messagesContainer.appendChild(loadingElement);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
  }

  showConnectionWarning() {
    const messagesContainer = document.getElementById('chatbot-messages');
    if (messagesContainer && !this.isLoading) {
      this.addMessage(
        {
          en: '⚠️ It looks like you\'ve lost your internet connection. Please check your connection and try again.',
          ta: '⚠️ தெரிகிறது நீங்கள் உங்கள் இணைய இணைப்பை இழந்துவிட்டீர்கள். தயவுசெய்து உங்கள் இணைப்பை சரிபார்க்கவும் மற்றும் மீண்டும் முயற்சி செய்யவும்.'
        },
        'bot'
      );
    }
  }

  saveChatHistory() {
    try {
      localStorage.setItem(this.storageKey, JSON.stringify(this.messages));
    } catch (e) {
      console.error('Could not save chat history:', e);
    }
  }

  loadChatHistory() {
    try {
      const saved = localStorage.getItem(this.storageKey);
      if (saved) {
        this.messages = JSON.parse(saved);
        return true;
      }
    } catch (e) {
      console.error('Could not load chat history:', e);
    }
    return false;
  }

  clearChatHistory() {
    try {
      localStorage.removeItem(this.storageKey);
      this.messages = [];
      document.getElementById('chatbot-messages').innerHTML = '';
      this.loadInitialMessage();
    } catch (e) {
      console.error('Could not clear chat history:', e);
    }
  }

  startSpecializedChat(addictionType) {
    this.presetAddiction = addictionType;
    this.conversationId = this.generateConversationId(); // Fresh session for specialized chat
    this.messages = [];
    this.storageKey = `maruvaalvu_chat_${this.conversationId}`;
    
    // Update Header UI
    const title = document.getElementById('chatbot-header-title');
    const subtitle = document.getElementById('chatbot-header-subtitle');
    if (addictionType === 'alcohol') {
      if (title) title.textContent = 'Maruvaalvu AI - Alcohol';
      if (subtitle) subtitle.textContent = 'Alcohol Recovery Support';
    } else if (addictionType === 'smoking') {
      if (title) title.textContent = 'Maruvaalvu AI - Smoking';
      if (subtitle) subtitle.textContent = 'Smoking Cessation Support';
    } else if (addictionType === 'substance') {
      if (title) title.textContent = 'Maruvaalvu AI - Substance';
      if (subtitle) subtitle.textContent = 'Drug Recovery Support';
    } else {
      if (title) title.textContent = 'Maruvaalvu AI';
      if (subtitle) subtitle.textContent = 'Addiction Recovery Support';
    }

    // Apply specific color theme class
    const windowEl = document.getElementById('chatbot-window');
    if (windowEl) {
      windowEl.classList.remove('theme-alcohol', 'theme-smoking', 'theme-substance');
      windowEl.classList.add(`theme-${addictionType}`);
    }
    
    // Clear existing messages
    const messagesContainer = document.getElementById('chatbot-messages');
    if (messagesContainer) messagesContainer.innerHTML = '';
    
    // Reset progress bar
    const bar = document.getElementById('chatbot-progress');
    if (bar) bar.style.width = '0%';
    
    // Load initial message and open window
    this.loadInitialMessage();
    this.openWindow();
  }

  startGenericChat() {
    // Only reset if it was previously specialized or if it's empty
    if (this.presetAddiction !== null || this.messages.length === 0) {
      this.presetAddiction = null;
      this.conversationId = this.generateConversationId();
      this.messages = [];
      this.storageKey = `maruvaalvu_chat_${this.conversationId}`;
      
      const title = document.getElementById('chatbot-header-title');
      const subtitle = document.getElementById('chatbot-header-subtitle');
      if (title) title.textContent = 'Maruvaalvu AI';
      if (subtitle) subtitle.textContent = 'Addiction Recovery Support';

      // Revert to default blue theme class
      const windowEl = document.getElementById('chatbot-window');
      if (windowEl) {
        windowEl.classList.remove('theme-alcohol', 'theme-smoking', 'theme-substance');
      }
      
      const messagesContainer = document.getElementById('chatbot-messages');
      if (messagesContainer) messagesContainer.innerHTML = '';
      
      const bar = document.getElementById('chatbot-progress');
      if (bar) bar.style.width = '0%';
      
      this.loadInitialMessage();
    }
    this.openWindow();
  }
}

// Initialize chatbot when the page loads
const maruvaalvuChat = new MaruvvuChat();

function openChatWidget(addictionType) {
  if (maruvaalvuChat) {
    if (addictionType) {
      maruvaalvuChat.startSpecializedChat(addictionType);
    } else {
      maruvaalvuChat.startGenericChat();
    }
  }
}
