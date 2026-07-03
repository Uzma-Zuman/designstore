(function() {
  'use strict';

  var wsForm = document.getElementById('wsForm');
  var wsInput = document.getElementById('wsInput');
  var wsMessages = document.getElementById('wsMessages');
  var wsPreviewBody = document.getElementById('wsPreviewBody');
  var wsPreviewFooter = document.getElementById('wsPreviewFooter');
  var wsPreviewVersions = document.getElementById('wsPreviewVersions');
  var previewPanel = document.getElementById('wsPreviewPanel');
  var clearBtn = document.getElementById('clearChat');
  var newChatBtn = document.getElementById('newChatBtn');
  var closePreview = document.getElementById('closePreview');
  var sidebar = document.getElementById('aiSidebar');
  var sidebarOverlay = document.getElementById('sidebarOverlay');
  var mobileSidebarToggle = document.getElementById('mobileSidebarToggle');
  var mobilePreviewToggle = document.getElementById('mobilePreviewToggle');
  var wsDesignType = document.getElementById('wsDesignType');
  var saveDesignBtn = document.getElementById('saveDesignBtn');
  var shareBtn = document.getElementById('shareBtn');
  var openDesignBtn = document.getElementById('openDesignBtn');

  // Collection modal
  var collectionModal = document.getElementById('collectionModal');
  var createCollectionBtn = document.getElementById('createCollectionBtn');
  var closeCollectionModal = document.getElementById('closeCollectionModal');
  var cancelCollection = document.getElementById('cancelCollection');

  // Current state
  var currentDesignId = null;
  var currentDesignUrl = null;

  // Mobile toggle
  if (mobileSidebarToggle) {
    mobileSidebarToggle.addEventListener('click', function() {
      sidebar.classList.toggle('open');
      if (sidebarOverlay) sidebarOverlay.classList.toggle('visible');
    });
  }
  if (sidebarOverlay) {
    sidebarOverlay.addEventListener('click', function() {
      sidebar.classList.remove('open');
      sidebarOverlay.classList.remove('visible');
    });
  }
  if (mobilePreviewToggle) {
    mobilePreviewToggle.addEventListener('click', function() {
      previewPanel.classList.toggle('visible');
    });
  }
  if (closePreview) {
    closePreview.addEventListener('click', function() {
      previewPanel.classList.remove('visible');
    });
  }

  // Design type chips
  document.querySelectorAll('.ai-ws-chip[data-type]').forEach(function(chip) {
    chip.addEventListener('click', function() {
      document.querySelectorAll('.ai-ws-chip[data-type]').forEach(function(c) {
        c.classList.remove('active-chip');
      });
      this.classList.add('active-chip');
      if (wsDesignType) wsDesignType.value = this.dataset.type;
    });
  });

  function escapeHtml(text) {
    var d = document.createElement('div');
    d.textContent = text;
    return d.innerHTML;
  }

  function scrollToBottom() {
    if (wsMessages) wsMessages.scrollTop = wsMessages.scrollHeight;
  }

  function addMsg(type, html) {
    if (!wsMessages) return;
    var div = document.createElement('div');
    div.className = 'ai-ws-msg ai-ws-msg-' + type;
    var avatarEl = type === 'user'
      ? '{{ user.username|first|upper }}'
      : '<i class="ri-ai-generate"></i>';
    div.innerHTML = '<div class="ai-ws-msg-avatar">' + avatarEl + '</div><div class="ai-ws-msg-body"><div class="ai-ws-msg-text">' + html + '</div></div>';
    wsMessages.appendChild(div);
    scrollToBottom();
  }

  function addTyping() {
    if (!wsMessages) return;
    if (document.getElementById('wsTyping')) return;
    var div = document.createElement('div');
    div.className = 'ai-ws-msg ai-ws-msg-ai';
    div.id = 'wsTyping';
    div.innerHTML = '<div class="ai-ws-msg-avatar"><i class="ri-ai-generate"></i></div><div class="ai-ws-msg-body"><div class="ai-ws-msg-text"><div class="ai-ws-typing"><span></span><span></span><span></span></div></div></div>';
    wsMessages.appendChild(div);
    scrollToBottom();
  }

  function removeTyping() {
    var el = document.getElementById('wsTyping');
    if (el) el.remove();
  }

  function showPreview(prompt) {
    if (!wsPreviewBody) return;
    if (previewPanel) previewPanel.classList.add('visible');
    wsPreviewBody.innerHTML =
      '<div class="ai-ws-mockup-preview">' +
        '<div class="ai-ws-mockup-bar"><span></span><span></span><span></span></div>' +
        '<div class="ai-ws-mockup-screen">' +
          '<div class="ai-ws-mockup-header"><div style="width:60%;height:12px;background:var(--gold-border);border-radius:6px;"></div></div>' +
          '<div class="ai-ws-mockup-stats"><div></div><div></div><div></div><div></div></div>' +
          '<div class="ai-ws-mockup-chart"><div></div><div></div><div></div><div></div></div>' +
          '<div class="ai-ws-mockup-table"><div></div><div></div></div>' +
        '</div>' +
        '<div class="ai-ws-mockup-label" style="padding:12px 16px;font-size:11px;color:var(--text-muted);text-align:center;border-top:1px solid var(--border-default);">' +
          escapeHtml(prompt).substring(0, 60) +
        '</div>' +
      '</div>';
    if (wsPreviewFooter) wsPreviewFooter.style.display = 'block';
    if (wsPreviewVersions) wsPreviewVersions.style.display = 'block';
  }

  function buildResponseHtml(prompt, designId) {
    var mockups = [
      {icon:'ri-dashboard-line', label:'Dashboard'},
      {icon:'ri-bar-chart-line', label:'Analytics'},
      {icon:'ri-settings-4-line', label:'Settings'},
    ];
    var cards = mockups.map(function(m) {
      return '<div class="ai-gen-result-card"><div class="ai-gen-result-icon"><i class="' + m.icon + '"></i></div><span>' + m.label + '</span></div>';
    }).join('');

    return '<p>I\'ve generated a design for <strong>"' + escapeHtml(prompt) + '"</strong></p>' +
      '<div class="ai-gen-results-grid">' + cards + '</div>' +
      '<div class="ai-gen-msg-actions">' +
        '<span class="ai-gen-action view-design-btn" data-id="' + designId + '"><i class="ri-eye-line"></i> Open Design</span>' +
        '<span class="ai-gen-action regenerate-btn"><i class="ri-refresh-line"></i> Regenerate</span>' +
        '<span class="ai-gen-action" onclick="navigator.clipboard.writeText(\'' + escapeHtml(prompt) + '\')"><i class="ri-file-copy-line"></i> Copy Prompt</span>' +
      '</div>';
  }

  function getCookie(name) {
    var value = '; ' + document.cookie;
    var parts = value.split('; ' + name + '=');
    if (parts.length === 2) return parts.pop().split(';').shift();
  }

  function handleSubmit(event) {
    event.preventDefault();
    if (!wsForm || !wsInput) return;

    var prompt = wsInput.value.trim();
    if (!prompt) return;

    addMsg('user', '<p>' + escapeHtml(prompt) + '</p>');
    addTyping();
    showPreview(prompt);

    var formData = new FormData(wsForm);
    wsInput.value = '';

    // Add design type if chip active
    var activeTypeChip = document.querySelector('.ai-ws-chip[data-type].active-chip');
    if (activeTypeChip && wsDesignType) {
      wsDesignType.value = activeTypeChip.dataset.type;
    }

    var url = wsForm.getAttribute('action');

    fetch(url, {
      method: 'POST',
      body: formData,
      headers: {'X-Requested-With': 'XMLHttpRequest'}
    })
    .then(function(r) {
      return r.json().then(function(data) {
        return {status: r.status, data: data};
      });
    })
    .then(function(result) {
      removeTyping();
      if (result.data.error) {
        addMsg('ai', '<p>⚠️ ' + escapeHtml(result.data.error) + '</p>');
        if (result.data.upgrade_url) {
          addMsg('ai', '<p style="text-align:center"><a href="' + result.data.upgrade_url + '" class="btn-primary btn-sm">Upgrade Now</a></p>');
        }
        return;
      }

      var designId = result.data.design_id;
      currentDesignId = designId;
      currentDesignUrl = '/ai-generator/design/' + designId + '/';

      addMsg('ai', buildResponseHtml(prompt, designId));

      // Update sidebar
      var historyList = document.getElementById('sidebarConversations');
      if (historyList) {
        var empty = historyList.querySelector('.ai-ws-empty');
        if (empty) empty.remove();
        var newItem = document.createElement('a');
        newItem.className = 'ai-ws-history-item active';
        newItem.href = currentDesignUrl;
        newItem.innerHTML = '<i class="ri-message-3-line"></i><span>' + prompt.substring(0, 24) + '</span>';
        var label = historyList.parentNode.querySelector('.ai-ws-history-label');
        if (label) label.after(newItem);
      }

      // Update preview footer with design actions
      if (saveDesignBtn) saveDesignBtn.dataset.id = designId;
      if (shareBtn) shareBtn.dataset.id = designId;
      if (openDesignBtn) {
        openDesignBtn.dataset.id = designId;
        openDesignBtn.style.display = 'flex';
      }

      // Download buttons
      document.querySelectorAll('.ai-ws-preview-action[data-format]').forEach(function(btn) {
        btn.dataset.id = designId;
      });
    })
    .catch(function() {
      removeTyping();
      addMsg('ai', '<p>⚠️ Something went wrong. Please try again.</p>');
    });
  }

  // Bind form submit
  if (wsForm) wsForm.addEventListener('submit', handleSubmit);

  // Prompt chips (delegated)
  document.addEventListener('click', function(e) {
    var chip = e.target.closest('.ai-ws-chip[data-prompt]');
    if (!chip) return;
    var prompt = chip.getAttribute('data-prompt');
    if (wsInput) {
      wsInput.value = prompt;
      if (wsForm) wsForm.dispatchEvent(new Event('submit', {cancelable: true}));
    }
  });

  // View design button
  document.addEventListener('click', function(e) {
    var viewBtn = e.target.closest('.view-design-btn');
    if (!viewBtn) return;
    var id = viewBtn.dataset.id;
    if (id) window.location.href = '/ai-generator/design/' + id + '/';
  });

  // Regenerate buttons (delegated)
  document.addEventListener('click', function(e) {
    var btn = e.target.closest('.regenerate-btn');
    if (!btn) return;
    var msgEl = btn.closest('.ai-ws-msg');
    if (msgEl) msgEl.remove();
    if (wsInput) {
      wsInput.value = 'Regenerate the previous design with some variations';
      wsInput.focus();
    }
  });

  // Clear chat
  if (clearBtn) {
    clearBtn.addEventListener('click', function() {
      if (!wsMessages) return;
      wsMessages.innerHTML = '';
      currentDesignId = null;
      addMsg('ai',
        '<p>Chat cleared. Start fresh!</p>' +
        '<div class="ai-ws-prompt-suggestions">' +
          '<span class="ai-ws-suggestion-label">Try:</span>' +
          '<div class="ai-ws-suggestion-chips">' +
            '<button class="ai-ws-chip" data-prompt="SaaS Dashboard">SaaS Dashboard</button>' +
            '<button class="ai-ws-chip" data-prompt="Banking App">Banking App</button>' +
            '<button class="ai-ws-chip" data-prompt="Landing Page">Landing Page</button>' +
          '</div>' +
        '</div>'
      );
      if (wsPreviewBody) {
        wsPreviewBody.innerHTML = '<div class="ai-ws-preview-empty"><div class="ai-ws-preview-empty-icon"><i class="ri-ai-generate"></i></div><h3>No Design Yet</h3><p>Generate a design and the preview will appear here.</p></div>';
      }
      if (wsPreviewFooter) wsPreviewFooter.style.display = 'none';
      if (wsPreviewVersions) wsPreviewVersions.style.display = 'none';
    });
  }

  // New chat
  if (newChatBtn) {
    newChatBtn.addEventListener('click', function() {
      if (clearBtn) clearBtn.click();
      if (sidebar) sidebar.classList.remove('open');
      if (sidebarOverlay) sidebarOverlay.classList.remove('visible');
    });
  }

  // Preview device switching
  var deviceBtns = document.querySelectorAll('.ai-ws-preview-header-btn[id^="previewDevice"]');
  deviceBtns.forEach(function(btn) {
    btn.addEventListener('click', function() {
      deviceBtns.forEach(function(b) { b.classList.remove('active'); });
      this.classList.add('active');
      var deviceClass = 'preview-device-desktop';
      if (this.id === 'previewDeviceTablet') deviceClass = 'preview-device-tablet';
      if (this.id === 'previewDeviceMobile') deviceClass = 'preview-device-mobile';
      if (wsPreviewBody) {
        wsPreviewBody.classList.remove('preview-device-desktop', 'preview-device-tablet', 'preview-device-mobile');
        wsPreviewBody.classList.add(deviceClass);
      }
    });
  });

  // Save design
  if (saveDesignBtn) {
    saveDesignBtn.addEventListener('click', function() {
      var id = this.dataset.id;
      if (!id) return;
      var formData = new FormData();
      formData.append('csrfmiddlewaretoken', getCookie('csrftoken'));
      fetch('/ai-generator/api/design/' + id + '/save/', {
        method: 'POST',
        body: formData,
        headers: {'X-Requested-With': 'XMLHttpRequest'}
      })
      .then(function(r) { return r.json(); })
      .then(function(d) {
        if (d.status === 'ok') {
          saveDesignBtn.innerHTML = d.is_saved ? '<i class="ri-save-fill" style="color:var(--gold)"></i>' : '<i class="ri-save-line"></i>';
        }
      });
    });
  }

  // Share
  if (shareBtn) {
    shareBtn.addEventListener('click', function() {
      var id = this.dataset.id;
      if (!id) return;
      var formData = new FormData();
      formData.append('is_public', 'true');
      formData.append('csrfmiddlewaretoken', getCookie('csrftoken'));
      fetch('/ai-generator/api/design/' + id + '/share/', {
        method: 'POST',
        body: formData,
        headers: {'X-Requested-With': 'XMLHttpRequest'}
      })
      .then(function(r) { return r.json(); })
      .then(function(d) {
        if (d.share_url) {
          navigator.clipboard.writeText(d.share_url).then(function() {
            shareBtn.innerHTML = '<i class="ri-check-line" style="color:var(--success)"></i>';
            setTimeout(function() { shareBtn.innerHTML = '<i class="ri-share-line"></i>'; }, 2000);
          }).catch(function() {
            prompt('Share this link:', d.share_url);
          });
        }
      });
    });
  }

  // Open design in editor
  if (openDesignBtn) {
    openDesignBtn.addEventListener('click', function() {
      var id = this.dataset.id;
      if (id) window.location.href = '/ai-generator/design/' + id + '/';
    });
  }

  // Download buttons in preview
  document.querySelectorAll('.ai-ws-preview-action[data-format]').forEach(function(btn) {
    btn.addEventListener('click', function() {
      var id = this.dataset.id;
      var fmt = this.dataset.format;
      if (!id) return;
      var formData = new FormData();
      formData.append('format', fmt);
      formData.append('csrfmiddlewaretoken', getCookie('csrftoken'));
      fetch('/ai-generator/api/design/' + id + '/download/', {
        method: 'POST',
        body: formData,
        headers: {'X-Requested-With': 'XMLHttpRequest'}
      });
    });
  });

  // Collection modal
  if (createCollectionBtn) {
    createCollectionBtn.addEventListener('click', function() {
      if (collectionModal) collectionModal.style.display = 'flex';
    });
  }
  if (closeCollectionModal) {
    closeCollectionModal.addEventListener('click', function() {
      collectionModal.style.display = 'none';
    });
  }
  if (cancelCollection) {
    cancelCollection.addEventListener('click', function() {
      collectionModal.style.display = 'none';
    });
  }
  if (collectionModal) {
    collectionModal.addEventListener('click', function(e) {
      if (e.target === this) this.style.display = 'none';
    });
    var collectionForm = collectionModal.querySelector('form');
    if (collectionForm) {
      collectionForm.addEventListener('submit', function(e) {
        e.preventDefault();
        var input = this.querySelector('input[name="name"]');
        if (!input.value.trim()) return;
        var formData = new FormData(this);
        fetch(this.action, {
          method: 'POST',
          body: formData,
          headers: {'X-Requested-With': 'XMLHttpRequest'}
        })
        .then(function(r) { return r.json(); })
        .then(function(d) {
          if (d.status === 'ok') {
            collectionModal.style.display = 'none';
            input.value = '';
            location.reload();
          }
        });
      });
    }
  }

  // Sidebar search
  var sidebarSearch = document.getElementById('sidebarSearch');
  if (sidebarSearch) {
    sidebarSearch.addEventListener('input', function() {
      var q = this.value.toLowerCase().trim();
      var items = document.querySelectorAll('.ai-ws-history-item');
      items.forEach(function(item) {
        var text = item.textContent.toLowerCase();
        item.style.display = text.includes(q) ? 'flex' : 'none';
      });
    });
  }

  // Auto-fill prompt from sessionStorage
  var storedPrompt = sessionStorage.getItem('ai_prompt');
  if (storedPrompt && wsInput) {
    wsInput.value = storedPrompt;
    sessionStorage.removeItem('ai_prompt');
  }

  // Model selector
  var modelSelector = document.getElementById('modelSelector');
  if (modelSelector) {
    modelSelector.addEventListener('change', function() {
      var modelTag = document.querySelector('.model-tag');
      if (modelTag) modelTag.textContent = this.value.replace('DesignAI ', 'v');
    });
  }

})();
