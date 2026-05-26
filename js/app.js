const BASE_URL = 'http://localhost:8000';
const Api = {
  async request(method, path, body = null, requiresAuth = true) {
    const headers = { 'Content-Type': 'application/json' };
    
    if (requiresAuth) {
      const token = localStorage.getItem('lyceum-token');
      if (!token) {
        throw new Error('No token');
      }
      headers['Authorization'] = `Bearer ${token}`;
    }

    const opts = { method, headers };
    if (body) opts.body = JSON.stringify(body);

    const response = await fetch(BASE_URL + path, opts);
    
    if (response.status === 401) {
      localStorage.removeItem('lyceum-token');
      localStorage.removeItem('lyceum-user');
      window.location.href = 'login.html';
      throw new Error('Unauthorized');
    }
    
    if (!response.ok) {
      const error = await response.json().catch(() => ({}));
      throw new Error(error.detail || `Ошибка ${response.status}`);
    }
    
    if (response.status === 204) {
      return null;
    }
    
    return response.json();
  },
  
  get(path, requiresAuth = true) {
    return this.request('GET', path, null, requiresAuth);
  },
  
  post(path, body, requiresAuth = true) {
    return this.request('POST', path, body, requiresAuth);
  },
  
  put(path, body, requiresAuth = true) {
    return this.request('PUT', path, body, requiresAuth);
  },
  
  delete(path, requiresAuth = true) {
    return this.request('DELETE', path, null, requiresAuth);
  }
};

function showToast(message, type = 'success') {
  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  toast.textContent = message;
  toast.style.cssText = `position:fixed; bottom:20px; right:20px; background:${type === 'error' ? '#e53e3e' : type === 'info' ? '#4299e1' : '#48bb78'}; color:white; padding:12px 20px; border-radius:8px; z-index:1000; animation:slideIn 0.3s ease`;
  document.body.appendChild(toast);
  setTimeout(() => toast.remove(), 3000);
}
const Utils = {
  formatDate(dateStr) {
    if (!dateStr) return '';
    const d = new Date(dateStr);
    return d.toLocaleDateString('ru-RU', { day: 'numeric', month: 'short', year: 'numeric' });
  },
  
  formatTime(dateStr) {
    if (!dateStr) return '';
    const d = new Date(dateStr);
    const now = new Date();
    const diff = now - d;
    if (diff < 60000) return 'только что';
    if (diff < 3600000) return `${Math.floor(diff / 60000)} мин назад`;
    if (diff < 86400000) return `${Math.floor(diff / 3600000)} ч назад`;
    return d.toLocaleDateString('ru-RU', { day: 'numeric', month: 'short' });
  },
  
  initials(name) {
    if (!name) return '?';
    const parts = name.split(' ');
    if (parts.length === 1) return parts[0].charAt(0).toUpperCase();
    return (parts[0].charAt(0) + parts[1].charAt(0)).toUpperCase();
  },
  
  avatarColor(name) {
    const colors = ['#c0392b', '#2980b9', '#27ae60', '#8e44ad', '#d35400', '#16a085'];
    let hash = 0;
    for (let i = 0; i < (name || 'A').length; i++) {
      hash = ((hash << 5) - hash) + (name || 'A').charCodeAt(i);
      hash |= 0;
    }
    return colors[Math.abs(hash) % colors.length];
  },
  
  escapeHtml(str) {
    if (!str) return '';
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
  }
};

const Theme = {
  KEY: 'lyceum-theme',
  get() { return localStorage.getItem(this.KEY) || 'light'; },
  set(val) {
    localStorage.setItem(this.KEY, val);
    document.documentElement.setAttribute('data-theme', val);
  },
  toggle() {
    this.set(this.get() === 'dark' ? 'light' : 'dark');
  },
  init() {
    this.set(this.get());
    document.querySelectorAll('.theme-toggle').forEach(btn => {
      btn.addEventListener('click', () => this.toggle());
    });
  }
};

function renderLayout(activePage) {
  const user = JSON.parse(localStorage.getItem('lyceum-user') || 'null');
  
  document.body.innerHTML = `
    <div class="app-layout">
      <header class="topbar">
        <a class="topbar-logo" href="feed.html">Лицей<span>Net</span></a>
        <div class="topbar-search">
          <span class="topbar-search-icon">🔍</span>
          <input type="text" id="global-search" placeholder="Поиск...">
        </div>
        <div class="topbar-actions">
          <button class="topbar-theme-btn theme-toggle">🌙</button>
          <a href="messages.html" class="topbar-theme-btn">✉️</a>
          <a href="profile.html" class="topbar-avatar">${user ? Utils.initials(user.full_name) : '?'}</a>
        </div>
      </header>
      <aside class="sidebar">
        <div class="sidebar-section">
          <div class="sidebar-section-label">Навигация</div>
          <a class="sidebar-link ${activePage === 'feed' ? 'active' : ''}" href="feed.html">📰 Лента</a>
          <a class="sidebar-link ${activePage === 'messages' ? 'active' : ''}" href="messages.html">✉️ Сообщения</a>
          <a class="sidebar-link ${activePage === 'groups' ? 'active' : ''}" href="groups.html">👥 Сообщества</a>
          <a class="sidebar-link ${activePage === 'profile' ? 'active' : ''}" href="profile.html">👤 Профиль</a>
        </div>
        <div class="sidebar-section">
          <div class="sidebar-section-label">Аккаунт</div>
          <a class="sidebar-link" href="#" id="logout-btn">🚪 Выйти</a>
        </div>
      </aside>
      <main class="main-content" id="main-content"></main>
      <aside class="right-panel" id="right-panel"></aside>
    </div>
  `;
  
  Theme.init();
  
  document.getElementById('logout-btn')?.addEventListener('click', (e) => {
    e.preventDefault();
    localStorage.removeItem('lyceum-token');
    localStorage.removeItem('lyceum-user');
    window.location.href = 'login.html';
  });
  
  document.getElementById('global-search')?.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && e.target.value.trim()) {
      window.location.href = `users.html?q=${encodeURIComponent(e.target.value.trim())}`;
    }
  });
}
document.addEventListener('DOMContentLoaded', () => {
  Theme.init();
});