function renderLayout(activePage) {
  let user = null;
  try {
    user = JSON.parse(localStorage.getItem('lyceum-user') || 'null');
  } catch(e) {
    user = null;
  }
  
  const token = localStorage.getItem('lyceum-token');
  if (!token && activePage !== 'login' && activePage !== 'register') {
    window.location.href = 'login.html';
    return;
  }
  
  document.body.innerHTML = `
    <div class="app-layout">
      <!-- TOP BAR -->
      <header class="topbar">
        <a class="topbar-logo" href="feed.html">Лицей<span>Net</span></a>

        <div class="topbar-search">
          <span class="topbar-search-icon">🔍</span>
          <input type="text" id="global-search" placeholder="Поиск пользователей и групп...">
        </div>

        <div class="topbar-actions">
          <button class="topbar-theme-btn theme-toggle" title="Сменить тему">🌙</button>
          <a href="messages.html" class="topbar-theme-btn" title="Сообщения" style="text-decoration:none;font-size:1rem">✉️</a>
          <a href="profile.html" class="topbar-avatar" title="${user ? user.full_name : ''}">${user ? getInitials(user.full_name || user.username) : '?'}</a>
        </div>
      </header>

      <!-- SIDEBAR -->
      <aside class="sidebar">
        <div class="sidebar-section">
          <div class="sidebar-section-label">Навигация</div>
          <a class="sidebar-link ${activePage==='feed'?'active':''}" href="feed.html">
            <span class="sidebar-link-icon">📰</span> Лента
          </a>
          <a class="sidebar-link ${activePage==='messages'?'active':''}" href="messages.html">
            <span class="sidebar-link-icon">✉️</span> Сообщения
          </a>
          <a class="sidebar-link ${activePage==='groups'?'active':''}" href="groups.html">
            <span class="sidebar-link-icon">👥</span> Сообщества
          </a>
          <a class="sidebar-link ${activePage==='profile'?'active':''}" href="profile.html">
            <span class="sidebar-link-icon">👤</span> Мой профиль
          </a>
        </div>

        <div class="sidebar-section">
          <div class="sidebar-section-label">Аккаунт</div>
          <a class="sidebar-link" href="#" id="logout-btn">
            <span class="sidebar-link-icon">🚪</span> Выйти
          </a>
        </div>
      </aside>

      <!-- MAIN + RIGHT injected by each page -->
      <main class="main-content" id="main-content"></main>
      <aside class="right-panel" id="right-panel"></aside>
    </div>
  `;
  initTheme();
  const logoutBtn = document.getElementById('logout-btn');
  if (logoutBtn) {
    logoutBtn.addEventListener('click', (e) => { 
      e.preventDefault(); 
      localStorage.removeItem('lyceum-token');
      localStorage.removeItem('lyceum-user');
      window.location.href = 'login.html';
    });
  }
  const gs = document.getElementById('global-search');
  if (gs) {
    gs.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && gs.value.trim()) {
        window.location.href = `users.html?q=${encodeURIComponent(gs.value.trim())}`;
      }
    });
  }
}
function getInitials(name) {
  if (!name) return '?';
  const parts = name.split(' ');
  if (parts.length === 1) return parts[0].charAt(0).toUpperCase();
  return (parts[0].charAt(0) + parts[1].charAt(0)).toUpperCase();
}
function getAvatarColor(name) {
  const colors = ['#c0392b', '#2980b9', '#27ae60', '#8e44ad', '#d35400', '#16a085'];
  let hash = 0;
  for (let i = 0; i < (name || 'A').length; i++) {
    hash = ((hash << 5) - hash) + (name || 'A').charCodeAt(i);
    hash |= 0;
  }
  return colors[Math.abs(hash) % colors.length];
}
function initTheme() {
  const theme = localStorage.getItem('lyceum-theme') || 'light';
  document.documentElement.setAttribute('data-theme', theme);
  
  document.querySelectorAll('.theme-toggle').forEach(btn => {
    btn.addEventListener('click', () => {
      const currentTheme = document.documentElement.getAttribute('data-theme');
      const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
      document.documentElement.setAttribute('data-theme', newTheme);
      localStorage.setItem('lyceum-theme', newTheme);
      btn.textContent = newTheme === 'dark' ? '☀️' : '🌙';
    });
    btn.textContent = theme === 'dark' ? '☀️' : '🌙';
  });
}