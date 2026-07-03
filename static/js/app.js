// ========================================
// DesignStore — Main Application JS v2.0
// Premium Interactions & Animations
// ========================================

(function() {
  'use strict';

  // ========================================================================
  // DOM READY
  // ========================================================================
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }

  function init() {
    initNavbar();
    initMobileMenu();
    initSearchOverlay();
    initScrollTop();
    initRevealAnimations();
    initCounters();
    initFaqAccordion();
    initActiveNavLink();
    initSortSelect();
    initDashboardSidebar();
    initAdminSidebar();
    initTabSwitching();
    initThemeToggle();
    initNotificationDropdown();
    initLiveSearch();
    initWishlistButtons();
    initCarousels();
    initToast();
    initMessages();
    initSmoothScroll();
    initLazyLoading();
    initViewToggle();
    initStarRating();
  }

  // ========================================================================
  // UTILITY HELPERS
  // ========================================================================
  function getCSRF() {
    var el = document.querySelector('[name=csrfmiddlewaretoken]');
    return el ? el.value : '';
  }

  function getUrlParam(name) {
    return new URLSearchParams(window.location.search).get(name) || '';
  }

  function debounce(fn, ms) {
    var timer;
    return function() {
      var ctx = this, args = arguments;
      clearTimeout(timer);
      timer = setTimeout(function() { fn.apply(ctx, args); }, ms);
    };
  }

  // ========================================================================
  // NAVBAR SCROLL EFFECT
  // ========================================================================
  function initNavbar() {
    var navbar = document.getElementById('navbar');
    if (!navbar) return;
    var ticking = false;
    function onScroll() {
      if (!ticking) {
        requestAnimationFrame(function() {
          navbar.classList.toggle('scrolled', window.scrollY > 50);
          ticking = false;
        });
        ticking = true;
      }
    }
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }

  // ========================================================================
  // MOBILE MENU
  // ========================================================================
  function initMobileMenu() {
    var btn = document.getElementById('mobileBtn');
    var menu = document.getElementById('mobileMenu');
    if (!btn || !menu) return;

    function toggle(open) {
      var isOpen = arguments.length ? open : !menu.classList.contains('open');
      menu.classList.toggle('open', isOpen);
      var icon = btn.querySelector('i');
      if (icon) icon.className = isOpen ? 'ri-close-line' : 'ri-menu-line';
      document.body.style.overflow = isOpen ? 'hidden' : '';
    }

    btn.addEventListener('click', function() { toggle(); });

    menu.querySelectorAll('.mobile-menu-toggle').forEach(function(toggleBtn) {
      toggleBtn.addEventListener('click', function() {
        var expanded = this.getAttribute('aria-expanded') === 'true';
        this.setAttribute('aria-expanded', !expanded);
        var sublinks = this.nextElementSibling;
        if (sublinks) sublinks.classList.toggle('open');
      });
    });

    menu.querySelectorAll('a').forEach(function(link) {
      link.addEventListener('click', function() { toggle(false); });
    });
  }

  // ========================================================================
  // THEME TOGGLE (Light / Dark)
  // ========================================================================
  function initThemeToggle() {
    var btn = document.getElementById('themeToggle');
    if (!btn) return;
    var icon = btn.querySelector('i');
    var html = document.documentElement;
    var stored = localStorage.getItem('theme');

    function apply(theme) {
      html.setAttribute('data-theme', theme);
      localStorage.setItem('theme', theme);
      if (icon) {
        icon.className = theme === 'light' ? 'ri-moon-line' : 'ri-sun-line';
      }
      var meta = document.getElementById('themeColor');
      if (meta) {
        meta.content = theme === 'light' ? '#FAFAFA' : '#050816';
      }
    }

    if (stored) {
      apply(stored);
    } else {
      var prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
      apply(prefersDark ? 'dark' : 'light');
    }

    btn.addEventListener('click', function() {
      var current = html.getAttribute('data-theme') || 'dark';
      apply(current === 'dark' ? 'light' : 'dark');
    });
  }

  // ========================================================================
  // SEARCH OVERLAY
  // ========================================================================
  function initSearchOverlay() {
    var btn = document.getElementById('searchBtn');
    var overlay = document.getElementById('searchOverlay');
    var closeBtn = document.getElementById('searchClose');
    var input = document.getElementById('searchInput');
    if (!btn || !overlay) return;

    function open() {
      overlay.classList.add('open');
      document.body.style.overflow = 'hidden';
      if (input) setTimeout(function() { input.focus(); }, 200);
    }

    function close() {
      overlay.classList.remove('open');
      document.body.style.overflow = '';
    }

    btn.addEventListener('click', open);
    if (closeBtn) closeBtn.addEventListener('click', close);
    document.addEventListener('keydown', function(e) {
      if (e.key === 'Escape' && overlay.classList.contains('open')) close();
    });
    overlay.addEventListener('click', function(e) {
      if (e.target === overlay) close();
    });
  }

  // ========================================================================
  // SCROLL TO TOP
  // ========================================================================
  function initScrollTop() {
    var btn = document.getElementById('scrollTop');
    if (!btn) return;
    var ticking = false;
    window.addEventListener('scroll', function() {
      if (!ticking) {
        requestAnimationFrame(function() {
          btn.classList.toggle('visible', window.scrollY > 400);
          ticking = false;
        });
        ticking = true;
      }
    }, { passive: true });
    btn.addEventListener('click', function() {
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });
  }

  // ========================================================================
  // SCROLL REVEAL ANIMATIONS (Intersection Observer)
  // ========================================================================
  function initRevealAnimations() {
    var observer = new IntersectionObserver(function(entries) {
      entries.forEach(function(entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('show');
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.08, rootMargin: '0px 0px -40px 0px' });

    document.querySelectorAll('.reveal, .reveal-left, .reveal-right, .reveal-scale').forEach(function(el) {
      observer.observe(el);
    });

    // Stagger children
    document.querySelectorAll('.stagger-children').forEach(function(parent) {
      Array.from(parent.children).forEach(function(child, i) {
        child.style.transitionDelay = (i * 0.08) + 's';
        observer.observe(child);
      });
    });
  }

  // ========================================================================
  // COUNTER ANIMATION
  // ========================================================================
  function initCounters() {
    var observer = new IntersectionObserver(function(entries) {
      entries.forEach(function(entry) {
        if (entry.isIntersecting) {
          animateCounter(entry.target);
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.5 });

    document.querySelectorAll('.count').forEach(function(el) {
      observer.observe(el);
    });

    function animateCounter(el) {
      var target = parseFloat(el.getAttribute('data-count')) || 0;
      var suffix = el.getAttribute('data-count').includes('+') ? '+' : '';
      var duration = 1500;
      var start = performance.now();

      function update(now) {
        var progress = Math.min((now - start) / duration, 1);
        var eased = 1 - Math.pow(1 - progress, 3);
        var current = Math.floor(eased * target);
        el.textContent = current + suffix;
        if (progress < 1) requestAnimationFrame(update);
        else el.textContent = target + suffix;
      }
      requestAnimationFrame(update);
    }
  }

  // ========================================================================
  // FAQ ACCORDION
  // ========================================================================
  function initFaqAccordion() {
    document.querySelectorAll('.faq-question').forEach(function(btn) {
      btn.addEventListener('click', function() {
        var item = btn.parentElement;
        var isActive = item.classList.contains('active');
        document.querySelectorAll('.faq-item').forEach(function(other) {
          other.classList.remove('active');
        });
        if (!isActive) item.classList.add('active');
      });
    });
  }

  // ========================================================================
  // ACTIVE NAV LINK
  // ========================================================================
  function initActiveNavLink() {
    var current = window.location.pathname;
    document.querySelectorAll('.nav-links a').forEach(function(link) {
      var href = link.getAttribute('href');
      if (href && current.startsWith(href) && href !== '/') {
        link.classList.add('active');
        link.setAttribute('aria-current', 'page');
      } else if (href === current) {
        link.classList.add('active');
        link.setAttribute('aria-current', 'page');
      }
    });
  }

  // ========================================================================
  // SORT SELECT AUTO-SUBMIT
  // ========================================================================
  function initSortSelect() {
    document.querySelectorAll('.sort-select').forEach(function(select) {
      select.addEventListener('change', function() { this.form.submit(); });
    });
  }

  // ========================================================================
  // DASHBOARD SIDEBAR
  // ========================================================================
  function initDashboardSidebar() {
    var toggle = document.getElementById('sidebarToggle');
    var sidebar = document.getElementById('dashboardSidebar');
    var overlay = document.getElementById('sidebarOverlay');
    if (!toggle || !sidebar) return;

    function open() { sidebar.classList.add('open'); if (overlay) overlay.classList.add('show'); document.body.style.overflow = 'hidden'; }
    function close() { sidebar.classList.remove('open'); if (overlay) overlay.classList.remove('show'); document.body.style.overflow = ''; }

    toggle.addEventListener('click', function() {
      if (sidebar.classList.contains('open')) close(); else open();
    });
    if (overlay) overlay.addEventListener('click', close);
  }

  // ========================================================================
  // ADMIN SIDEBAR
  // ========================================================================
  function initAdminSidebar() {
    var toggle = document.getElementById('adminSidebarToggle');
    var sidebar = document.getElementById('adminSidebar');
    var overlay = document.getElementById('adminOverlay');
    if (!toggle || !sidebar) return;

    function open() { sidebar.classList.add('open'); if (overlay) overlay.classList.add('show'); }
    function close() { sidebar.classList.remove('open'); if (overlay) overlay.classList.remove('show'); }

    toggle.addEventListener('click', function() {
      if (sidebar.classList.contains('open')) close(); else open();
    });
    if (overlay) overlay.addEventListener('click', close);
  }

  // ========================================================================
  // TAB SWITCHING
  // ========================================================================
  function initTabSwitching() {
    // User dashboard tabs
    var tabLinks = document.querySelectorAll('[data-tab]');
    var tabContents = document.querySelectorAll('.tab-content');
    if (tabLinks.length) {
      function activateTab(tabId) {
        tabLinks.forEach(function(l) { l.classList.remove('active'); });
        tabContents.forEach(function(c) { c.classList.remove('active'); });
        var activeLink = document.querySelector('[data-tab="' + tabId + '"]');
        var activeContent = document.getElementById(tabId);
        if (activeLink) activeLink.classList.add('active');
        if (activeContent) activeContent.classList.add('active');
        var sidebar = document.getElementById('dashboardSidebar');
        if (sidebar && sidebar.classList.contains('open')) {
          document.getElementById('sidebarToggle').click();
        }
      }

      tabLinks.forEach(function(link) {
        link.addEventListener('click', function(e) {
          e.preventDefault();
          var tabId = link.getAttribute('data-tab');
          activateTab(tabId);
          history.replaceState(null, '', '#' + tabId);
        });
      });

      var hash = window.location.hash.replace('#', '');
      if (hash && document.getElementById(hash)) activateTab(hash);
    }

    // Admin tabs
    var adminTabLinks = document.querySelectorAll('.admin-nav-link[data-tab]');
    var adminTabContents = document.querySelectorAll('.admin-tab-content');
    if (adminTabLinks.length) {
      function activateAdminTab(tabId) {
        adminTabLinks.forEach(function(l) { l.classList.remove('active'); });
        adminTabContents.forEach(function(c) { c.classList.remove('active'); });
        var activeLink = document.querySelector('.admin-nav-link[data-tab="' + tabId + '"]');
        var activeContent = document.getElementById(tabId);
        if (activeLink) activeLink.classList.add('active');
        if (activeContent) activeContent.classList.add('active');
      }

      adminTabLinks.forEach(function(link) {
        link.addEventListener('click', function(e) {
          e.preventDefault();
          var tabId = link.getAttribute('data-tab');
          activateAdminTab(tabId);
          history.replaceState(null, '', '#' + tabId);
        });
      });

      var adminHash = window.location.hash.replace('#', '');
      if (adminHash && document.getElementById(adminHash)) activateAdminTab(adminHash);
    }
  }

  // ========================================================================
  // NOTIFICATION DROPDOWN
  // ========================================================================
  function initNotificationDropdown() {
    var bell = document.getElementById('notifBell');
    var dropdown = document.getElementById('notifDropdown');
    if (!bell || !dropdown) return;

    var body = dropdown.querySelector('.notif-dropdown-body');
    var loadUrl = body ? body.getAttribute('data-url') : '';
    // Transform /mark/0/ to /data/
    if (loadUrl) loadUrl = loadUrl.replace(/\/mark\/\d+\/$/, '/data/');

    function loadNotifications() {
      if (!body || !loadUrl) return;
      fetch(loadUrl)
        .then(function(r) { return r.json(); })
        .then(function(data) {
          var html = '';
          if (data.notifications && data.notifications.length) {
            data.notifications.forEach(function(n) {
              var icon = n.type === 'wishlist' ? 'ri-heart-3-fill' :
                         n.type === 'download' ? 'ri-download-2-fill' :
                         n.type === 'order' ? 'ri-shopping-bag-4-fill' : 'ri-notification-4-fill';
              html += '<a href="' + (n.link || '#') + '" class="notif-dropdown-item' + (n.is_read ? '' : ' unread') + '">';
              html += '<div class="notif-dropdown-icon"><i class="' + icon + '"></i></div>';
              html += '<div class="notif-dropdown-text"><p>' + n.message + '</p><span class="text-muted">' + (n.time_ago || 'just now') + '</span></div>';
              html += '</a>';
            });
          } else {
            html = '<div class="notif-empty-dropdown"><i class="ri-notification-off-line" style="font-size:32px;display:block;margin-bottom:8px;"></i>No new notifications</div>';
          }
          body.innerHTML = html;
        })
        .catch(function() {});
    }

    bell.addEventListener('click', function(e) {
      e.stopPropagation();
      var isOpen = dropdown.classList.contains('open');
      dropdown.classList.toggle('open');
      if (!isOpen) loadNotifications();
    });

    document.addEventListener('click', function(e) {
      if (!dropdown.contains(e.target) && e.target !== bell) {
        dropdown.classList.remove('open');
      }
    });
  }

  // ========================================================================
  // LIVE SEARCH (AJAX)
  // ========================================================================
  function initLiveSearch() {
    var searchInput = document.getElementById('searchInput');
    var searchResults = document.getElementById('searchResults');
    if (!searchInput || !searchResults) return;

    var debounced = debounce(function() {
      var q = searchInput.value.trim();
      if (q.length < 2) {
        searchResults.innerHTML = '';
        searchResults.classList.remove('active');
        return;
      }

      var url = searchInput.getAttribute('data-live-url') + '?q=' + encodeURIComponent(q);
      fetch(url)
        .then(function(res) { return res.json(); })
        .then(function(data) {
          var html = '';
          if (data.designs && data.designs.length) {
            html += '<div class="sr-group"><div class="sr-label">Designs</div>';
            data.designs.forEach(function(d) {
              html += '<a href="/designs/' + d.id + '/" class="sr-item">';
              if (d.image) html += '<img src="' + d.image + '" alt="' + d.title + '" class="sr-thumb" loading="lazy">';
              else html += '<i class="ri-image-2-fill sr-thumb-icon"></i>';
              html += '<div class="sr-info"><strong>' + d.title + '</strong>';
              html += '<span class="text-muted">' + d.category + ' &middot; ' + (d.type === 'premium' ? '$' + d.price : 'Free') + '</span>';
              html += '</div></a>';
            });
            html += '</div>';
          }
          if (data.categories && data.categories.length) {
            html += '<div class="sr-group"><div class="sr-label">Categories</div>';
            data.categories.forEach(function(c) {
              html += '<a href="/designs/category/' + c.slug + '/" class="sr-item sr-cat"><i class="ri-folder-5-line"></i> ' + c.name + '</a>';
            });
            html += '</div>';
          }
          if (data.blogs && data.blogs.length) {
            html += '<div class="sr-group"><div class="sr-label">Blog Posts</div>';
            data.blogs.forEach(function(b) {
              html += '<a href="/blog/' + b.slug + '/" class="sr-item sr-blog"><i class="ri-article-line"></i> ' + b.title + '</a>';
            });
            html += '</div>';
          }
          if (!html) html = '<div class="sr-empty">No results found for "' + q + '"</div>';
          searchResults.innerHTML = html;
          searchResults.classList.add('active');
        })
        .catch(function() {});
    }, 300);

    searchInput.addEventListener('input', debounced);
    searchInput.addEventListener('keydown', function(e) {
      if (e.key === 'Escape') { searchResults.innerHTML = ''; searchResults.classList.remove('active'); }
    });
    document.addEventListener('click', function(e) {
      if (!searchResults.contains(e.target) && e.target !== searchInput) {
        searchResults.innerHTML = '';
        searchResults.classList.remove('active');
      }
    });
  }

  // ========================================================================
  // WISHLIST TOGGLE (AJAX)
  // ========================================================================
  function initWishlistButtons() {
    document.querySelectorAll('.wishlist-btn').forEach(function(btn) {
      btn.addEventListener('click', function(e) {
        e.preventDefault();
        var url = btn.getAttribute('data-url');
        if (!url) return;
        var csrf = getCSRF();
        fetch(url, {
          method: 'POST',
          headers: { 'X-CSRFToken': csrf, 'Content-Type': 'application/x-www-form-urlencoded' },
          body: 'csrfmiddlewaretoken=' + encodeURIComponent(csrf)
        })
        .then(function(res) { return res.json(); })
        .then(function(data) {
          var icon = btn.querySelector('i');
          if (data.status === 'added') {
            btn.classList.add('active');
            if (icon) icon.className = 'ri-heart-fill';
            btn.setAttribute('aria-label', 'Remove from wishlist');
          } else {
            btn.classList.remove('active');
            if (icon) icon.className = 'ri-heart-line';
            btn.setAttribute('aria-label', 'Add to wishlist');
          }
        })
        .catch(function() {});
      });
    });
  }

  // ========================================================================
  // CAROUSEL SYSTEM
  // ========================================================================
  function initCarousels() {
    document.querySelectorAll('.carousel-container').forEach(function(container) {
      new Carousel(container);
    });
  }

  function Carousel(container) {
    this.container = container;
    this.viewport = container.querySelector('.carousel-viewport');
    this.track = container.querySelector('.carousel-track');
    this.prevBtn = container.querySelector('.carousel-arrow-prev');
    this.nextBtn = container.querySelector('.carousel-arrow-next');
    this.dotsWrap = container.querySelector('.carousel-dots');
    if (!this.viewport || !this.track) return;

    this.items = Array.from(this.track.children);
    if (!this.items.length) return;

    this.autoPlay = container.getAttribute('data-autoplay') === 'true';
    this.autoPlayInterval = parseInt(container.getAttribute('data-autoplay-interval')) || 4000;
    this.dots = [];
    this.currentIndex = 0;
    this.autoTimer = null;

    this.buildDots();
    this.bindEvents();
    this.updateArrows();
    if (this.autoPlay) this.startAutoPlay();
  }

  Carousel.prototype.getGap = function() {
    var style = getComputedStyle(this.track);
    return parseInt(style.gap) || 30;
  };

  Carousel.prototype.getItemWidth = function() {
    if (!this.items.length) return 0;
    var first = this.items[0];
    var style = getComputedStyle(first);
    // width includes padding and border-box, but not gap
    var width = first.offsetWidth;
    // Get the flex-basis or computed width
    return width + this.getGap();
  };

  Carousel.prototype.getVisibleCount = function() {
    var w = this.getItemWidth();
    if (w <= 0) return 1;
    return Math.max(1, Math.round(this.viewport.offsetWidth / w));
  };

  Carousel.prototype.getMaxIndex = function() {
    var vis = this.getVisibleCount();
    return Math.max(0, this.items.length - vis);
  };

  Carousel.prototype.scrollTo = function(index) {
    index = Math.max(0, Math.min(index, this.getMaxIndex()));
    this.currentIndex = index;
    var w = this.getItemWidth();
    if (w <= 0) return;
    this.viewport.scrollTo({ left: index * w, behavior: 'smooth' });
    this.updateDots();
    this.updateArrows();
  };

  Carousel.prototype.buildDots = function() {
    var self = this;
    if (!this.dotsWrap) return;
    this.dotsWrap.innerHTML = '';
    var dotCount = this.getMaxIndex() + 1;
    for (var i = 0; i < dotCount; i++) {
      var dot = document.createElement('button');
      dot.className = 'carousel-dot' + (i === 0 ? ' active' : '');
      dot.setAttribute('aria-label', 'Go to slide ' + (i + 1));
      (function(idx) {
        dot.addEventListener('click', function() { self.scrollTo(idx); });
      })(i);
      this.dotsWrap.appendChild(dot);
      self.dots.push(dot);
    }
  };

  Carousel.prototype.updateDots = function() {
    var activeIndex = this.currentIndex;
    this.dots.forEach(function(d, i) {
      d.classList.toggle('active', i === activeIndex);
    });
  };

  Carousel.prototype.updateArrows = function() {
    if (!this.prevBtn || !this.nextBtn) return;
    var maxIndex = this.getMaxIndex();
    this.prevBtn.style.opacity = this.currentIndex <= 0 ? '0.3' : '1';
    this.nextBtn.style.opacity = this.currentIndex >= maxIndex ? '0.3' : '1';
  };

  Carousel.prototype.bindEvents = function() {
    var self = this;

    // Arrows
    if (this.prevBtn) {
      this.prevBtn.addEventListener('click', function() {
        self.scrollTo(self.currentIndex - 1);
      });
    }
    if (this.nextBtn) {
      this.nextBtn.addEventListener('click', function() {
        self.scrollTo(self.currentIndex + 1);
      });
    }

    // Scroll sync
    var ticking = false;
    this.viewport.addEventListener('scroll', function() {
      if (!ticking) {
        requestAnimationFrame(function() {
          var w = self.getItemWidth();
          if (w > 0) {
            self.currentIndex = Math.round(self.viewport.scrollLeft / w);
            self.currentIndex = Math.max(0, Math.min(self.currentIndex, self.getMaxIndex()));
            self.updateDots();
            self.updateArrows();
          }
          ticking = false;
        });
        ticking = true;
      }
    }, { passive: true });

    // Drag support
    (function(carousel) {
      var isDown = false;
      var startX, scrollStart;

      carousel.viewport.addEventListener('mousedown', function(e) {
        isDown = true;
        startX = e.pageX;
        scrollStart = carousel.viewport.scrollLeft;
        carousel.viewport.classList.add('dragging');
        if (carousel.autoPlay) carousel.stopAutoPlay();
      });

      window.addEventListener('mousemove', function(e) {
        if (!isDown) return;
        e.preventDefault();
        var walk = (e.pageX - startX) * 1.5;
        carousel.viewport.scrollLeft = scrollStart - walk;
      });

      window.addEventListener('mouseup', function() {
        if (isDown) {
          isDown = false;
          carousel.viewport.classList.remove('dragging');
          if (carousel.autoPlay) carousel.startAutoPlay();
        }
      });

      window.addEventListener('mouseleave', function() {
        if (isDown) {
          isDown = false;
          carousel.viewport.classList.remove('dragging');
        }
      });

      // Touch
      var touchStartX, touchScrollStart;
      carousel.viewport.addEventListener('touchstart', function(e) {
        touchStartX = e.touches[0].pageX;
        touchScrollStart = carousel.viewport.scrollLeft;
        if (carousel.autoPlay) carousel.stopAutoPlay();
      }, { passive: true });

      carousel.viewport.addEventListener('touchmove', function(e) {
        var walk = (e.touches[0].pageX - touchStartX) * 1.5;
        carousel.viewport.scrollLeft = touchScrollStart - walk;
      }, { passive: true });

      carousel.viewport.addEventListener('touchend', function() {
        if (carousel.autoPlay) setTimeout(function() { carousel.startAutoPlay(); }, 3000);
      }, { passive: true });
    })(self);

    // Resize
    var resizeTimer;
    window.addEventListener('resize', function() {
      clearTimeout(resizeTimer);
      resizeTimer = setTimeout(function() {
        // Rebuild dots on resize
        if (self.dotsWrap) {
          self.dots = [];
          self.dotsWrap.innerHTML = '';
          self.buildDots();
        }
        self.updateArrows();
      }, 200);
    });
  };

  Carousel.prototype.startAutoPlay = function() {
    var self = this;
    this.stopAutoPlay();
    this.autoTimer = setInterval(function() {
      var next = self.currentIndex + 1;
      if (next > self.getMaxIndex()) next = 0;
      self.scrollTo(next);
    }, this.autoPlayInterval);
  };

  Carousel.prototype.stopAutoPlay = function() {
    if (this.autoTimer) {
      clearInterval(this.autoTimer);
      this.autoTimer = null;
    }
  };

  // ========================================================================
  // TOAST NOTIFICATION SYSTEM
  // ========================================================================
  function initToast() {
    // Auto-initialize on page load
    var container = document.querySelector('.toast-container');
    if (!container) {
      container = document.createElement('div');
      container.className = 'toast-container';
      document.body.appendChild(container);
    }
  }

  window.showToast = function(message, type) {
    type = type || 'info';
    var container = document.querySelector('.toast-container');
    if (!container) {
      container = document.createElement('div');
      container.className = 'toast-container';
      document.body.appendChild(container);
    }

    var icons = { success: 'ri-checkbox-circle-fill', error: 'ri-close-circle-fill', warning: 'ri-alert-fill', info: 'ri-information-fill' };
    var toast = document.createElement('div');
    toast.className = 'toast ' + type;
    toast.innerHTML = '<i class="' + (icons[type] || icons.info) + ' toast-icon"></i><span class="toast-message">' + message + '</span><button class="toast-close" aria-label="Dismiss"><i class="ri-close-line"></i></button>';
    container.appendChild(toast);

    var closeBtn = toast.querySelector('.toast-close');
    closeBtn.addEventListener('click', function() { dismiss(toast); });

    var autoTimer = setTimeout(function() { dismiss(toast); }, 5000);

    function dismiss(el) {
      clearTimeout(autoTimer);
      el.classList.add('removing');
      setTimeout(function() { if (el.parentNode) el.parentNode.removeChild(el); }, 300);
    }

    toast.addEventListener('mouseenter', function() { clearTimeout(autoTimer); });
    toast.addEventListener('mouseleave', function() {
      autoTimer = setTimeout(function() { dismiss(toast); }, 3000);
    });
  };

  // ========================================================================
  // DJANGO MESSAGES → TOASTS
  // ========================================================================
  function initMessages() {
    var alerts = document.querySelectorAll('.alert');
    alerts.forEach(function(el) {
      var type = 'info';
      if (el.classList.contains('alert-success')) type = 'success';
      else if (el.classList.contains('alert-error') || el.classList.contains('alert-danger')) type = 'error';
      else if (el.classList.contains('alert-warning')) type = 'warning';
      var message = el.textContent.trim();
      if (message) window.showToast(message, type);
      el.style.display = 'none';
    });
  }

  // ========================================================================
  // SMOOTH SCROLL FOR ANCHOR LINKS
  // ========================================================================
  function initSmoothScroll() {
    document.querySelectorAll('a[href^="#"]').forEach(function(anchor) {
      anchor.addEventListener('click', function(e) {
        var target = document.querySelector(this.getAttribute('href'));
        if (target) {
          e.preventDefault();
          target.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
      });
    });
  }

  // ========================================================================
  // LAZY LOADING IMAGES
  // ========================================================================
  function initLazyLoading() {
    if ('loading' in HTMLImageElement.prototype) {
      document.querySelectorAll('img[loading="lazy"]').forEach(function(img) {
        img.src = img.getAttribute('data-src') || img.src;
      });
    } else {
      var observer = new IntersectionObserver(function(entries) {
        entries.forEach(function(entry) {
          if (entry.isIntersecting) {
            var img = entry.target;
            var src = img.getAttribute('data-src');
            if (src) { img.src = src; img.removeAttribute('data-src'); }
            observer.unobserve(img);
          }
        });
      });
      document.querySelectorAll('img[data-src]').forEach(function(img) {
        observer.observe(img);
      });
    }
  }

  // ========================================================================
  // VIEW TOGGLE (Grid / List)
  // ========================================================================
  function initViewToggle() {
    var grid = document.querySelector('.designs-grid');
    var toggles = document.querySelectorAll('.view-toggle button');
    if (!grid || !toggles.length) return;

    toggles.forEach(function(btn) {
      btn.addEventListener('click', function() {
        toggles.forEach(function(b) { b.classList.remove('active'); });
        btn.classList.add('active');
        var view = btn.getAttribute('data-view');
        if (view === 'list') {
          grid.classList.add('list-view');
        } else {
          grid.classList.remove('list-view');
        }
        // Save preference
        try { localStorage.setItem('designstore-view', view); } catch(e) {}
      });
    });

    // Restore preference
    try {
      var saved = localStorage.getItem('designstore-view');
      if (saved) {
        var activeBtn = document.querySelector('.view-toggle button[data-view="' + saved + '"]');
        if (activeBtn) activeBtn.click();
      }
    } catch(e) {}
  }

  // ========================================================================
  // STAR RATING INTERACTION
  // ========================================================================
  function initStarRating() {
    document.querySelectorAll('.star-rating').forEach(function(rating) {
      var labels = rating.querySelectorAll('label');
      labels.forEach(function(label) {
        label.addEventListener('click', function() {
          labels.forEach(function(l) { l.style.color = ''; });
          var current = label;
          var found = false;
          // Since it's flex-direction: row-reverse, we color in reverse
          for (var i = labels.length - 1; i >= 0; i--) {
            if (labels[i] === current) found = true;
            if (found) labels[i].style.color = 'var(--gold)';
          }
        });
      });
    });
  }

})();
