/**
 * SenColis PWA Relais - Integration Example
 * Exemple d'intégration du Design System
 */

import TopAppBar from '../shared/components/TopAppBar.js';
import BottomNavBar from '../shared/components/BottomNavBar.js';

// État de l'application
const state = {
  user: null,
  isOnline: navigator.onLine,
  currentPage: 'home',
  notifications: 0
};

/**
 * Initialiser le Design System
 */
function initializeDesignSystem() {
  // TopAppBar
  const topBar = new TopAppBar({
    logoSrc: '../shared/assets/logo.svg',
    title: 'SenColis - Relais',
    showProfile: true,
    showNotifications: state.notifications > 0,
    onProfileClick: handleProfileClick,
    onNotificationClick: handleNotificationsClick
  });
  topBar.mount('#app-header');

  // BottomNavBar (pour PWA mobile)
  const navBar = new BottomNavBar({
    items: [
      { id: 'home', label: 'Accueil', icon: 'home' },
      { id: 'tracking', label: 'Suivi', icon: 'tracking' },
      { id: 'scan', label: 'Scanner', icon: 'scan' },
      { id: 'profile', label: 'Profil', icon: 'profile' }
    ],
    activeItem: 'home',
    onItemClick: handleNavigation
  });
  navBar.mount('#app-nav');
}

/**
 * Gérer la navigation
 */
function handleNavigation(pageId) {
  state.currentPage = pageId;
  console.log(`Navigated to: ${pageId}`);
  
  // Mettre à jour les vues
  switch (pageId) {
    case 'home':
      showDashboard();
      break;
    case 'tracking':
      showTracking();
      break;
    case 'scan':
      showScanner();
      break;
    case 'profile':
      showProfile();
      break;
  }
}

/**
 * Afficher le tableau de bord
 */
function showDashboard() {
  const dashboard = document.getElementById('dashboard-view');
  const login = document.getElementById('login-view');
  
  if (state.user) {
    login.hidden = true;
    dashboard.hidden = false;
  }
}

/**
 * Afficher le suivi
 */
function showTracking() {
  console.log('Showing tracking');
}

/**
 * Afficher le scanner
 */
function showScanner() {
  console.log('Showing scanner');
}

/**
 * Afficher le profil
 */
function showProfile() {
  console.log('Showing profile');
}

/**
 * Gérer le clic sur le profil
 */
function handleProfileClick() {
  console.log('Profile clicked');
  showProfile();
}

/**
 * Gérer les notifications
 */
function handleNotificationsClick() {
  console.log(`${state.notifications} notifications`);
}

/**
 * Mettre à jour le statut de connexion réseau
 */
function updateNetworkStatus() {
  const networkEl = document.querySelector('.network');
  if (networkEl) {
    state.isOnline = navigator.onLine;
    networkEl.textContent = state.isOnline ? 'En ligne' : 'Hors ligne';
    networkEl.style.color = state.isOnline ? '#22c55e' : '#ef4444';
  }
}

/**
 * Initialiser les événements
 */
function initializeEvents() {
  // Événements réseau
  window.addEventListener('online', updateNetworkStatus);
  window.addEventListener('offline', updateNetworkStatus);
  
  // Mettre à jour le statut initial
  updateNetworkStatus();
}

/**
 * Point d'entrée principal
 */
function initialize() {
  console.log('Initializing SenColis Relais PWA...');
  
  // Initialiser le design system
  initializeDesignSystem();
  
  // Initialiser les événements
  initializeEvents();
  
  // Le reste de l'application s'initialise ici
  console.log('Application ready!');
}

// Initialiser au chargement du document
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initialize);
} else {
  initialize();
}

// Export pour les tests
export { initialize, handleNavigation, updateNetworkStatus };
