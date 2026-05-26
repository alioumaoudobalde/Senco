/**
 * SenColis Design System - Components Index
 * Export centralisé pour tous les composants réutilisables
 */

// Composants
export { default as TopAppBar } from './components/TopAppBar.js';
export { default as BottomNavBar } from './components/BottomNavBar.js';
export { default as Card } from './components/Card.js';

/**
 * Usage simplifiée :
 * 
 * import { TopAppBar, BottomNavBar, Card } from '../shared/index.js';
 * 
 * const topBar = new TopAppBar({ title: 'SenColis' });
 * topBar.mount('#header');
 * 
 * const navBar = new BottomNavBar({
 *   items: [
 *     { id: 'home', label: 'Accueil', icon: 'home' },
 *     // ...
 *   ]
 * });
 * navBar.mount('#nav');
 */
