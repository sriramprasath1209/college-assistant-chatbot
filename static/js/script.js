/* CampusQuery Frontend Controller */

(() => {
  const STORAGE_KEY = "campusquery_conversations_v1";

  const state = {
    activeView: "home",
    sessionId: null,
    activeChatId: null,
    conversations: [],
    isSending: false,
  };

  // DOM References
  const appShell = document.querySelector(".app-shell");
  const navTabs = document.querySelectorAll(".nav-tab");
  const viewPanels = {
    home: document.getElementById("homeView"),
    chat: document.getElementById("chatView"),
    help: document.getElementById("helpView"),
  };

  const askNowBtn = document.getElementById("askNowBtn");
  const startChatBtn = document.getElementById("startChatBtn");
  const learnMoreBtn = document.getElementById("learnMoreBtn");

  const commonChipsEl = document.getElementById("commonChips");

  const chatMessagesEl = document.getElementById("chatMessages");
  const chatForm = document.getElementById("chatForm");
  const messageInput = document.getElementById("messageInput");
  const sendBtn = document.getElementById("sendBtn");
  const errorBanner = document.getElementById("errorBanner");

  function formatTime(date = new Date()) {
    return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  }

  function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
  }

  async function startFreshChat() {
    clearError();
    try {
      const res = await fetch("/api/chat/reset", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: state.sessionId }),
      });
      if (res.ok) {
        const data = await res.json();
        state.sessionId = data.session_id || null;
      }
    } catch (_err) {
      state.sessionId = null;
    }

    const freshConv = {
      id: "chat_" + Date.now(),
      title: "New Campus Chat",
      sessionId: state.sessionId,
      updatedAt: formatTime(),
      messages: [createWelcomeBotMessage()],
    };
    state.conversations = [freshConv];
    state.activeChatId = freshConv.id;
    saveHistoryToStorage();
    renderChatMessages();
    switchView("chat");
  }

  function switchView(viewName) {
    if (!viewPanels[viewName]) return;
    state.activeView = viewName;
    if (appShell) {
      appShell.classList.toggle("chat-active", viewName === "chat");
    }
    Object.entries(viewPanels).forEach(([key, el]) => {
      el.classList.toggle("active", key === viewName);
    });
    navTabs.forEach((tab) => {
      tab.classList.toggle("active", tab.dataset.view === viewName);
    });
    if (viewName === "chat") {
      messageInput.focus();
      scrollToBottom();
    }
  }

  function showError(message) {
    errorBanner.textContent = message;
    errorBanner.hidden = false;
  }

  function clearError() {
    errorBanner.hidden = true;
    errorBanner.textContent = "";
  }

  function scrollToBottom() {
    chatMessagesEl.scrollTop = chatMessagesEl.scrollHeight;
  }

  function loadHistoryFromStorage() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (raw) {
        const parsed = JSON.parse(raw);
        if (Array.isArray(parsed)) {
          state.conversations = parsed.slice(0, 20);
        }
      }
    } catch (_err) {
      state.conversations = [];
    }
  }

  function saveHistoryToStorage() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state.conversations.slice(0, 20)));
    } catch (_err) {
      // Ignore storage quota issues
    }
  }

  function getActiveConversation() {
    return state.conversations.find((c) => c.id === state.activeChatId) || null;
  }

  function ensureActiveConversation() {
    let active = getActiveConversation();
    if (!active) {
      active = {
        id: "chat_" + Date.now(),
        title: "New Campus Chat",
        sessionId: state.sessionId,
        updatedAt: formatTime(),
        messages: [createWelcomeBotMessage()],
      };
      state.conversations.unshift(active);
      state.activeChatId = active.id;
      saveHistoryToStorage();
    }
    return active;
  }

  function createWelcomeBotMessage() {
    return {
      sender: "bot",
      text:
        "Hello! I'm CampusQuery, your Smart Campus Companion for Aurelia Institute of Technology.\n\n" +
        "I can help you with admissions, departments, courses, fees, scholarships, examinations, library services, hostel facilities, placements and campus information.\n\n" +
        "What would you like to know?",
      categoryName: "CampusQuery · Online",
      time: formatTime(),
      suggestions: [
        "What is the admission process?",
        "What departments are available?",
        "What are the fees?",
      ],
    };
  }

  function renderChatMessages() {
    const active = ensureActiveConversation();
    chatMessagesEl.innerHTML = "";
    active.messages.forEach((msg) => {
      chatMessagesEl.appendChild(buildMessageElement(msg));
    });
    scrollToBottom();
  }

  function buildMessageElement(msg) {
    const row = document.createElement("div");
    row.className = `message-row ${msg.sender === "user" ? "user" : "bot"}`;

    const avatar = document.createElement("div");
    avatar.className = "message-avatar";
    avatar.innerHTML =
      msg.sender === "user"
        ? `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="8" r="4"/><path d="M5 20a7 7 0 0 1 14 0"/></svg>`
        : `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="8" width="18" height="12" rx="4"/><path d="M12 2v6M8 14h.01M16 14h.01"/></svg>`;

    const bubble = document.createElement("div");
    bubble.className = "message-bubble";

    if (msg.sender === "bot" && msg.categoryName) {
      const badge = document.createElement("span");
      badge.className = "message-meta-badge";
      badge.textContent = msg.subtopic ? `${msg.categoryName} · ${msg.subtopic}` : msg.categoryName;
      bubble.appendChild(badge);
    }

    const p = document.createElement("p");
    p.className = "message-text";
    p.textContent = msg.text;
    bubble.appendChild(p);

    if (msg.sender === "bot" && Array.isArray(msg.suggestions) && msg.suggestions.length > 0) {
      const sugWrap = document.createElement("div");
      sugWrap.className = "followup-suggestions";
      msg.suggestions.forEach((sugText) => {
        const chip = document.createElement("button");
        chip.type = "button";
        chip.className = "followup-chip";
        chip.textContent = sugText;
        chip.addEventListener("click", () => sendQuery(sugText));
        sugWrap.appendChild(chip);
      });
      bubble.appendChild(sugWrap);
    }

    const time = document.createElement("span");
    time.className = "message-time";
    time.textContent = msg.time || formatTime();
    bubble.appendChild(time);

    row.appendChild(avatar);
    row.appendChild(bubble);
    return row;
  }

  function appendTypingIndicator() {
    const row = document.createElement("div");
    row.id = "typingRow";
    row.className = "message-row bot";
    row.innerHTML = `
      <div class="message-avatar">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="8" width="18" height="12" rx="4"/><path d="M12 2v6M8 14h.01M16 14h.01"/></svg>
      </div>
      <div class="message-bubble">
        <div class="typing-dots" aria-label="CampusQuery is thinking">
          <span></span><span></span><span></span>
        </div>
      </div>
    `;
    chatMessagesEl.appendChild(row);
    scrollToBottom();
  }

  function removeTypingIndicator() {
    const el = document.getElementById("typingRow");
    if (el) el.remove();
  }

  function renderSuggestions(data) {
    commonChipsEl.innerHTML = "";
    (data.common_questions || []).forEach((item) => {
      const chip = document.createElement("button");
      chip.type = "button";
      chip.className = "common-chip";
      chip.textContent = item.label;
      chip.addEventListener("click", () => sendQuery(item.query));
      commonChipsEl.appendChild(chip);
    });
  }

  async function sendQuery(rawText) {
    const text = (rawText || "").trim();
    if (!text) {
      showError("Please type a question before sending.");
      return;
    }
    if (state.isSending) return;

    clearError();
    switchView("chat");

    const active = ensureActiveConversation();
    if (active.title === "New Campus Chat") {
      active.title = text.length > 34 ? text.slice(0, 34) + "…" : text;
    }

    const userMsg = {
      sender: "user",
      text,
      time: formatTime(),
    };
    active.messages.push(userMsg);
    active.updatedAt = formatTime();
    chatMessagesEl.appendChild(buildMessageElement(userMsg));
    scrollToBottom();

    messageInput.value = "";
    state.isSending = true;
    sendBtn.disabled = true;
    appendTypingIndicator();

    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: text,
          session_id: active.sessionId || state.sessionId,
        }),
      });

      const data = await response.json();
      removeTypingIndicator();

      if (!response.ok || !data.success) {
        showError(data.error || "Unable to process your question right now.");
        return;
      }

      state.sessionId = data.session_id;
      active.sessionId = data.session_id;

      const botMsg = {
        sender: "bot",
        text: data.response,
        categoryName: data.category_name,
        subtopic: data.subtopic,
        suggestions: data.suggestions || [],
        time: formatTime(),
      };
      active.messages.push(botMsg);
      active.updatedAt = formatTime();
      chatMessagesEl.appendChild(buildMessageElement(botMsg));
      saveHistoryToStorage();
      scrollToBottom();
    } catch (_err) {
      removeTypingIndicator();
      showError("Connection error: could not reach CampusQuery backend. Please verify the server is running.");
    } finally {
      state.isSending = false;
      sendBtn.disabled = false;
      messageInput.focus();
    }
  }

  async function initializeApp() {
    loadHistoryFromStorage();
    if (state.conversations.length > 0) {
      state.activeChatId = state.conversations[0].id;
      state.sessionId = state.conversations[0].sessionId || null;
    } else {
      ensureActiveConversation();
    }
    renderChatMessages();

    // Load suggestions from backend API
    try {
      const sugRes = await fetch("/api/suggestions");
      if (sugRes.ok) {
        const sugData = await sugRes.json();
        renderSuggestions(sugData);
      }
    } catch (_err) {
      showError("Failed to load suggested questions from backend.");
    }
  }

  // Event Bindings
  navTabs.forEach((tab) => {
    tab.addEventListener("click", () => switchView(tab.dataset.view));
  });

  askNowBtn.addEventListener("click", () => switchView("chat"));
  startChatBtn.addEventListener("click", startFreshChat);
  learnMoreBtn.addEventListener("click", () => switchView("help"));

  document.querySelectorAll(".topic-pill").forEach((pill) => {
    pill.addEventListener("click", () => sendQuery(pill.dataset.query));
  });

  chatForm.addEventListener("submit", (event) => {
    event.preventDefault();
    sendQuery(messageInput.value);
  });

  initializeApp();
})();
