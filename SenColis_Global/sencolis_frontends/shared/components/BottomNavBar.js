/**
 * BottomNavBar Component
 * Reusable bottom navigation for mobile apps
 */
class BottomNavBar {
  constructor(options = {}) {
    this.items = options.items || [
      { id: 'home', label: 'Accueil', icon: 'home' },
      { id: 'tracking', label: 'Suivi', icon: 'tracking' },
      { id: 'scan', label: 'Scanner', icon: 'scan' },
      { id: 'profile', label: 'Profil', icon: 'profile' }
    ];
    this.activeItem = options.activeItem || 'home';
    this.onItemClick = options.onItemClick || null;
  }

  getIcon(iconName) {
    const icons = {
      home: '<svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor"><path d="M10 20v-6h4v6h5v-8h3L12 3 2 12h3v8z"/></svg>',
      tracking: '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="1"></circle><path d="M12 1v6m0 6v6"></path><path d="M4.22 4.22l4.24 4.24m2.12 2.12l4.24 4.24"></path><path d="M19.78 4.22l-4.24 4.24m-2.12 2.12l-4.24 4.24"></path></svg>',
      scan: '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 7v10a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V7M3 7l9-4 9 4"></path><path d="M12 11v6"></path></svg>',
      profile: '<svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm0 3c1.66 0 3 1.34 3 3s-1.34 3-3 3-3-1.34-3-3 1.34-3 3-3zm0 14.2c-2.5 0-4.71-1.28-6-3.22.03-1.99 4-3.08 6-3.08 1.99 0 5.97 1.09 6 3.08-1.29 1.94-3.5 3.22-6 3.22z"/></svg>',
      default: '<svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor"><circle cx="12" cy="12" r="1"></circle></svg>'
    };
    return icons[iconName] || icons.default;
  }

  render() {
    return `
      <nav class="bottom-nav-bar">
        ${this.items.map(item => `
          <button 
            class="nav-item ${this.activeItem === item.id ? 'active' : ''}" 
            data-nav-id="${item.id}"
            aria-label="${item.label}"
            aria-current="${this.activeItem === item.id ? 'page' : 'false'}"
          >
            ${this.getIcon(item.icon)}
            <span>${item.label}</span>
          </button>
        `).join('')}
      </nav>
    `;
  }

  mount(selector) {
    const container = document.querySelector(selector);
    if (!container) return;
    
    container.innerHTML = this.render();
    
    if (this.onItemClick) {
      container.querySelectorAll('.nav-item').forEach(btn => {
        btn.addEventListener('click', (e) => {
          const itemId = e.currentTarget.dataset.navId;
          this.setActive(itemId);
          this.onItemClick(itemId);
        });
      });
    }
  }

  setActive(itemId) {
    this.activeItem = itemId;
    document.querySelectorAll('.nav-item').forEach(btn => {
      btn.classList.remove('active');
      btn.setAttribute('aria-current', 'false');
    });
    const activeBtn = document.querySelector(`[data-nav-id="${itemId}"]`);
    if (activeBtn) {
      activeBtn.classList.add('active');
      activeBtn.setAttribute('aria-current', 'page');
    }
  }
}

export default BottomNavBar;
