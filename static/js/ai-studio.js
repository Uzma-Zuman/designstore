/*============================================
  AI DESIGN STUDIO — Main Application
  ============================================*/

(function() {
  'use strict';

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initStudio);
  } else {
    initStudio();
  }

  function initStudio() {
    initSidebar();
    initChat();
    initPreview();
    initInput();
    initToolbar();
    initDropZone();
    initKeyboard();
  }

  /* ===== SIDEBAR ===== */
  function initSidebar() {
    // New chat
    var newChatBtn = document.querySelector('.studio-new-chat-btn');
    if (newChatBtn) {
      newChatBtn.addEventListener('click', function() {
        window.location.reload();
      });
    }

    // Sidebar tabs
    var tabs = document.querySelectorAll('.studio-sidebar-tab');
    tabs.forEach(function(tab) {
      tab.addEventListener('click', function() {
        tabs.forEach(function(t) { t.classList.remove('active'); });
        tab.classList.add('active');
      });
    });

    // Search
    var searchInput = document.querySelector('.studio-sidebar-search input');
    if (searchInput) {
      searchInput.addEventListener('input', function() {
        var q = this.value.toLowerCase();
        document.querySelectorAll('.studio-chat-item').forEach(function(item) {
          var title = item.querySelector('.studio-chat-item-title');
          item.style.display = title && title.textContent.toLowerCase().includes(q) ? 'flex' : 'none';
        });
      });
    }

    // Toggle sidebar
    var toggleBtn = document.querySelector('.studio-toggle-sidebar');
    var sidebar = document.querySelector('.studio-sidebar');
    if (toggleBtn && sidebar) {
      toggleBtn.addEventListener('click', function() {
        sidebar.classList.toggle('collapsed');
      });
    }

    // Chat item click
    document.querySelectorAll('.studio-chat-item').forEach(function(item) {
      item.addEventListener('click', function(e) {
        if (e.target.closest('.studio-chat-item-more')) return;
        document.querySelectorAll('.studio-chat-item').forEach(function(i) { i.classList.remove('active'); });
        item.classList.add('active');
        // Load chat - would load from backend in production
      });
    });
  }

  /* ===== CHAT ===== */
  function initChat() {
    // Prompt chips
    document.querySelectorAll('.studio-prompt-chip').forEach(function(chip) {
      chip.addEventListener('click', function() {
        var text = chip.getAttribute('data-prompt') || chip.textContent.trim();
        var input = document.querySelector('.studio-input-field');
        if (input) {
          input.value = text;
          input.focus();
          autoResizeInput(input);
        }
      });
    });

    // Message actions (copy, etc.)
    document.querySelectorAll('.studio-msg-action-btn').forEach(function(btn) {
      btn.addEventListener('click', function() {
        var action = btn.getAttribute('data-action');
        if (action === 'copy') {
          var bubble = btn.closest('.studio-msg-bubble') || btn.closest('.studio-msg').querySelector('.studio-msg-bubble');
          if (bubble) {
            navigator.clipboard.writeText(bubble.textContent).catch(function() {});
            btn.innerHTML = '<i class="ri-check-line"></i>';
            setTimeout(function() { btn.innerHTML = '<i class="ri-file-copy-line"></i>'; }, 1500);
          }
        }
      });
    });
  }

  /* ===== PREVIEW ===== */
  function initPreview() {
    // Device switcher
    var deviceBtns = document.querySelectorAll('.studio-device-btn');
    var frame = document.querySelector('.studio-preview-frame');
    deviceBtns.forEach(function(btn) {
      btn.addEventListener('click', function() {
        deviceBtns.forEach(function(b) { b.classList.remove('active'); });
        btn.classList.add('active');
        if (frame) {
          var device = btn.getAttribute('data-device') || 'desktop';
          frame.className = 'studio-preview-frame ' + device;
        }
      });
    });

    // Zoom
    var zoomIn = document.querySelector('[data-zoom="in"]');
    var zoomOut = document.querySelector('[data-zoom="out"]');
    var canvas = document.querySelector('.studio-preview-canvas');
    var scale = 1;
    if (zoomIn && canvas) {
      zoomIn.addEventListener('click', function() {
        scale = Math.min(scale + 0.1, 2);
        canvas.style.transform = 'scale(' + scale + ')';
        canvas.style.transformOrigin = 'top center';
      });
    }
    if (zoomOut && canvas) {
      zoomOut.addEventListener('click', function() {
        scale = Math.max(scale - 0.1, 0.3);
        canvas.style.transform = 'scale(' + scale + ')';
        canvas.style.transformOrigin = 'top center';
      });
    }

    // Fullscreen
    var fullscreenBtn = document.querySelector('[data-preview="fullscreen"]');
    var previewPanel = document.querySelector('.studio-preview');
    if (fullscreenBtn && previewPanel) {
      fullscreenBtn.addEventListener('click', function() {
        previewPanel.classList.toggle('collapsed');
        fullscreenBtn.classList.toggle('active');
      });
    }

    // Toggle preview
    var togglePreview = document.querySelector('.studio-toggle-preview');
    if (togglePreview && previewPanel) {
      togglePreview.addEventListener('click', function() {
        previewPanel.classList.toggle('collapsed');
      });
    }
  }

  /* ===== INPUT ===== */
  function initInput() {
    var input = document.querySelector('.studio-input-field');
    var sendBtn = document.querySelector('.studio-generate-btn');
    var chatMessages = document.querySelector('.studio-chat-messages');
    var welcome = document.querySelector('.studio-welcome');

    if (!input || !sendBtn) return;

    // Auto-resize
    input.addEventListener('input', function() { autoResizeInput(input); });

    // Send on Enter (Shift+Enter for newline)
    input.addEventListener('keydown', function(e) {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
      }
    });

    sendBtn.addEventListener('click', sendMessage);

    function sendMessage() {
      var text = input.value.trim();
      if (!text) return;

      // Hide welcome
      if (welcome) welcome.style.display = 'none';

      // Add user message
      addMessage(text, 'user');

      // Clear input
      input.value = '';
      autoResizeInput(input);
      sendBtn.disabled = true;

      // Show typing
      showTyping();

      // Simulate AI response (replace with real API call)
      setTimeout(function() {
        hideTyping();
        simulateAIResponse(text);
        sendBtn.disabled = false;
        input.focus();
      }, 1500 + Math.random() * 1000);
    }

    function addMessage(text, type) {
      if (!chatMessages) return;
      var div = document.createElement('div');
      div.className = 'studio-msg ' + type;
      div.innerHTML = '<div class="studio-msg-avatar">' +
        (type === 'ai' ? '<i class="ri-ai-generate"></i>' : '<i class="ri-user-line"></i>') +
        '</div><div class="studio-msg-bubble">' + escapeHtml(text) +
        '</div><div class="studio-msg-actions">' +
        '<button class="studio-msg-action-btn" data-action="copy" title="Copy"><i class="ri-file-copy-line"></i></button>' +
        '</div>';
      chatMessages.appendChild(div);
      chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function simulateAIResponse(prompt) {
      if (!chatMessages) return;
      var responseText = 'I\'ll generate a professional design based on your request: "' + prompt + '"\n\n' +
        'Here\'s the preview of your generated design. You can view it in the right panel and switch between desktop, tablet, and mobile views.';

      var div = document.createElement('div');
      div.className = 'studio-msg ai';
      div.innerHTML = '<div class="studio-msg-avatar"><i class="ri-ai-generate"></i></div>' +
        '<div><div class="studio-msg-bubble">' + escapeHtml(responseText).replace(/\n/g, '<br>') +
        '</div><div class="studio-msg-actions">' +
        '<button class="studio-msg-action-btn" data-action="copy" title="Copy"><i class="ri-file-copy-line"></i></button>' +
        '<button class="studio-msg-action-btn" title="Regenerate"><i class="ri-refresh-line"></i></button>' +
        '<button class="studio-msg-action-btn" title="Favorite"><i class="ri-heart-line"></i></button>' +
        '</div></div>';
      chatMessages.appendChild(div);
      chatMessages.scrollTop = chatMessages.scrollHeight;

      // Update preview placeholder
      var placeholder = document.querySelector('.studio-preview-placeholder');
      if (placeholder) {
        placeholder.innerHTML = '<i class="ri-checkbox-circle-line" style="color:var(--success);opacity:1;"></i>' +
          '<p style="color:var(--text-primary);font-weight:500;">Design Generated</p>' +
          '<p>Switch between desktop, tablet, and mobile views using the device buttons above.</p>';
      }

      // Auto-add to sidebar
      addChatToSidebar(prompt);
    }
  }

  /* ===== TYPING ===== */
  function showTyping() {
    var chatMessages = document.querySelector('.studio-chat-messages');
    if (!chatMessages) return;
    var existing = document.querySelector('.studio-typing');
    if (existing) return;
    var div = document.createElement('div');
    div.className = 'studio-typing';
    div.innerHTML = '<div class="studio-typing-dots"><div class="studio-typing-dot"></div><div class="studio-typing-dot"></div><div class="studio-typing-dot"></div></div>';
    chatMessages.appendChild(div);
    chatMessages.scrollTop = chatMessages.scrollHeight;
  }

  function hideTyping() {
    var el = document.querySelector('.studio-typing');
    if (el) el.remove();
  }

  /* ===== TOOLBAR ===== */
  function initToolbar() {
    document.querySelectorAll('.studio-toolbar-btn').forEach(function(btn) {
      btn.addEventListener('click', function() {
        btn.classList.toggle('active');
        var dataset = btn.dataset;
        if (dataset.style) {
          document.querySelectorAll('[data-style]').forEach(function(b) {
            if (b.dataset.style !== dataset.style) b.classList.remove('active');
          });
        }
      });
    });
  }

  /* ===== DROP ZONE ===== */
  function initDropZone() {
    var inputArea = document.querySelector('.studio-input-area');
    if (!inputArea) return;

    var dropZone = document.createElement('div');
    dropZone.className = 'studio-drop-zone';
    dropZone.innerHTML = '<i class="ri-upload-cloud-line"></i><p>Drop files here</p>';
    inputArea.appendChild(dropZone);

    var body = document.body;
    body.addEventListener('dragover', function(e) { e.preventDefault(); dropZone.classList.add('dragging'); });
    body.addEventListener('dragleave', function(e) {
      if (!e.relatedTarget || !e.relatedTarget.closest) { dropZone.classList.remove('dragging'); }
    });
    body.addEventListener('drop', function(e) {
      e.preventDefault();
      dropZone.classList.remove('dragging');
    });
  }

  /* ===== KEYBOARD ===== */
  function initKeyboard() {
    document.addEventListener('keydown', function(e) {
      // Escape closes preview
      if (e.key === 'Escape') {
        var sidebar = document.querySelector('.studio-sidebar');
        var preview = document.querySelector('.studio-preview');
        if (sidebar && !sidebar.classList.contains('collapsed') && window.innerWidth <= 768) {
          sidebar.classList.add('collapsed');
        }
      }

      // Ctrl+K for search
      if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        e.preventDefault();
        var searchInput = document.querySelector('.studio-sidebar-search input');
        if (searchInput) searchInput.focus();
      }

      // Ctrl+N for new chat
      if ((e.ctrlKey || e.metaKey) && e.key === 'n') {
        e.preventDefault();
        window.location.reload();
      }
    });
  }

  /* ===== HELPERS ===== */
  function autoResizeInput(el) {
    el.style.height = 'auto';
    el.style.height = Math.min(el.scrollHeight, 120) + 'px';
  }

  function escapeHtml(text) {
    var div = document.createElement('div');
    div.appendChild(document.createTextNode(text));
    return div.innerHTML;
  }

  function addChatToSidebar(prompt) {
    var list = document.querySelector('.studio-sidebar-list');
    if (!list) return;
    var existing = list.querySelector('.studio-chat-item');
    if (existing) return; // Don't add duplicates in demo

    var now = new Date();
    var dateStr = now.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
    var item = document.createElement('div');
    item.className = 'studio-chat-item active';
    item.innerHTML = '<div class="studio-chat-item-icon"><i class="ri-message-line"></i></div>' +
      '<div class="studio-chat-item-info"><div class="studio-chat-item-title">' + escapeHtml(prompt.substring(0, 40)) + '</div>' +
      '<div class="studio-chat-item-date">' + dateStr + '</div></div>' +
      '<div class="studio-chat-item-more"><i class="ri-more-fill"></i></div>';
    list.insertBefore(item, list.firstChild);
  }

})();
