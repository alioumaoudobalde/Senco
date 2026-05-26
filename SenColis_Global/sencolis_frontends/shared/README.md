# SenColis Design System - Ressources Partagées

Ce dossier contient tous les éléments de design réutilisables pour les applications SenColis (PWA et web).

## Structure

```
shared/
├── assets/               # Logos et assets graphiques
│   └── logo.svg         # Logo SenColis principal (192x192, 512x512)
├── styles/              # Système de design CSS vanilla
│   ├── tokens.css       # Variables de design (couleurs, typographie, espacement)
│   ├── base.css         # Styles de base et resets
│   └── components.css   # Composants réutilisables
└── components/          # Composants JavaScript réutilisables
    ├── TopAppBar.js     # Barre d'en-tête
    ├── BottomNavBar.js  # Barre de navigation mobile
    └── Card.js          # Conteneur de carte
```

## Utilisation

### 1. Intégrer le Design System dans une Application

Ajoutez les liens de style dans le `<head>` de votre `index.html` :

```html
<!-- Design System -->
<link rel="stylesheet" href="../shared/styles/tokens.css">
<link rel="stylesheet" href="../shared/styles/base.css">
<link rel="stylesheet" href="../shared/styles/components.css">
<!-- App Styles -->
<link rel="stylesheet" href="styles.css">
```

### 2. Utiliser les Tokens de Design

Accédez aux variables CSS dans votre CSS personnalisé :

```css
/* Couleurs */
background-color: var(--color-primary);        /* #0046ad */
color: var(--color-secondary);                 /* #ff6b00 */
border: 1px solid var(--color-border);

/* Espacement */
padding: var(--spacing-lg);                    /* 1.5rem */
margin: var(--spacing-md);                     /* 1rem */
gap: var(--spacing-xl);                        /* 2rem */

/* Typographie */
font-size: var(--font-size-lg);
font-weight: var(--font-weight-bold);
line-height: var(--line-height-normal);

/* Bordures et Ombres */
border-radius: var(--radius-lg);
box-shadow: var(--shadow-md);

/* Transitions */
transition: color var(--transition-fast);
```

### 3. Utiliser les Composants CSS

Des classes réutilisables sont disponibles :

```html
<!-- TopAppBar -->
<header class="top-app-bar">
  <a href="/" class="top-app-bar-logo">
    <img src="../shared/assets/logo.svg" alt="SenColis Logo" />
    <span class="top-app-bar-title">SenColis</span>
  </a>
  <div class="top-app-bar-actions">
    <button class="top-app-bar-icon-btn">🔔</button>
  </div>
</header>

<!-- BottomNavBar -->
<nav class="bottom-nav-bar">
  <button class="nav-item active" data-nav-id="home">🏠 Accueil</button>
  <button class="nav-item" data-nav-id="tracking">📍 Suivi</button>
  <button class="nav-item" data-nav-id="scan">📱 Scanner</button>
  <button class="nav-item" data-nav-id="profile">👤 Profil</button>
</nav>

<!-- Card -->
<div class="card">
  <div class="card-header">
    <h3 class="card-title">Titre de la Carte</h3>
  </div>
  <div class="card-content">Contenu principal</div>
  <div class="card-footer">
    <button class="btn btn-primary">Action</button>
  </div>
</div>

<!-- Boutons -->
<button class="btn btn-primary">Primary</button>
<button class="btn btn-secondary">Secondary</button>
<button class="btn btn-success">Success</button>
<button class="btn btn-ghost">Ghost</button>

<!-- Badges -->
<span class="badge badge-success">Livré</span>
<span class="badge badge-warning">En cours</span>
<span class="badge badge-error">Erreur</span>

<!-- Alertes -->
<div class="alert alert-success">Opération réussie</div>
<div class="alert alert-warning">Attention requise</div>
<div class="alert alert-error">Erreur détectée</div>
```

### 4. Utiliser les Composants JavaScript (Avancé)

Pour plus d'interactivité, utilisez les composants JavaScript :

```javascript
// Import du composant TopAppBar
import TopAppBar from '../shared/components/TopAppBar.js';

// Initialiser le composant
const topBar = new TopAppBar({
  logoSrc: '../shared/assets/logo.svg',
  title: 'SenColis',
  showProfile: true,
  showNotifications: true,
  onProfileClick: () => console.log('Profile clicked'),
  onNotificationClick: () => console.log('Notifications clicked')
});

// Monter le composant
topBar.mount('#app-header');
```

## Palette de Couleurs

| Usage | Couleur | Code |
|-------|---------|------|
| Primaire (Bleu) | ![#0046ad](https://placehold.co/15x15/0046ad/0046ad) | `#0046ad` |
| Secondaire (Orange) | ![#ff6b00](https://placehold.co/15x15/ff6b00/ff6b00) | `#ff6b00` |
| Succès (Vert) | ![#22c55e](https://placehold.co/15x15/22c55e/22c55e) | `#22c55e` |
| Avertissement (Orange clair) | ![#f59e0b](https://placehold.co/15x15/f59e0b/f59e0b) | `#f59e0b` |
| Surface (Fond clair) | ![#faf8ff](https://placehold.co/15x15/faf8ff/faf8ff) | `#faf8ff` |

## Typographie

**Police :** Inter (fallback: ui-sans-serif, system-ui)

**Hiérarchie :**
- Titres: `font-weight-bold` `text-xl` à `text-3xl`
- Corps: `text-base` `text-gray-700`
- Labels: `font-medium` `text-sm` `text-gray-500`

## Responsive Design

Le système inclut des breakpoints pour mobile-first design:

```css
/* Mobile (par défaut) */
.container { padding: 0 var(--spacing-md); }

/* Tablette et plus (640px+) */
@media (min-width: 640px) {
  .container { padding: 0 var(--spacing-lg); }
}

/* Desktop (1024px+) */
@media (min-width: 1024px) {
  .container { padding: 0 var(--spacing-xl); }
}
```

## Conformité d'Accessibilité

Tous les composants incluent:
- Attributs `aria-label` pour les icônes
- Attributs `role` appropriés
- Contraste de couleurs WCAG AA
- Navigation au clavier complète
- Support des lecteurs d'écran

## Maintenance

Pour mettre à jour le système de design:

1. Modifiez `tokens.css` pour les variables globales
2. Modifiez `base.css` pour les styles de base
3. Modifiez `components.css` pour les styles des composants
4. Les changements s'appliquent automatiquement à toutes les applications

## Support

Pour les questions ou améliorations, consultez la documentation SenColis complète.
