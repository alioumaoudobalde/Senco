/**
 * TopAppBar Component
 * Reusable header component for all SenColis apps
 */
class TopAppBar {
  constructor(options = {}) {
    this.logoSrc = options.logoSrc || '../shared/assets/logo.svg';
    this.title = options.title || 'SenColis';
    this.showProfile = options.showProfile !== false;
    this.showNotifications = options.showNotifications !== false;
    this.onProfileClick = options.onProfileClick || null;
    this.onNotificationClick = options.onNotificationClick || null;
  }

  render() {
    return `
      <header class="top-app-bar">
        <a href="/" class="top-app-bar-logo">
          <img src="${this.logoSrc}" alt="SenColis Logo" />
          <span class="top-app-bar-title">${this.title}</span>
        </a>
        <div class="top-app-bar-actions">
          ${this.showNotifications ? `
            <button class="top-app-bar-icon-btn" id="notificationBtn" aria-label="Notifications">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"></path>
                <path d="M13.73 21a2 2 0 0 1-3.46 0"></path>
              </svg>
            </button>
          ` : ''}
          ${this.showProfile ? `
            <button class="top-app-bar-icon-btn" id="profileBtn" aria-label="Profile">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path>
                <circle cx="12" cy="7" r="4"></circle>
              </svg>
            </button>
          ` : ''}
        </div>
      </header>
    `;
  }

  mount(selector) {
    const container = document.querySelector(selector);
    if (!container) return;
    
    container.innerHTML = this.render();
    
    if (this.showProfile && this.onProfileClick) {
      document.getElementById('profileBtn')?.addEventListener('click', this.onProfileClick);
    }
    
    if (this.showNotifications && this.onNotificationClick) {
      document.getElementById('notificationBtn')?.addEventListener('click', this.onNotificationClick);
    }
  }
}

export default TopAppBar;
