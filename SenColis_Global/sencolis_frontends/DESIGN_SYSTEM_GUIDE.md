# Guide d'Intégration - Design System SenColis

Ce guide explique comment intégrer et utiliser le nouveau système de design pour toutes les applications SenColis.

## 📋 Vue d'ensemble

Le système de design SenColis fournit:
- **Tokens CSS** - Variables de couleur, typographie, espacement
- **Styles de base** - Resets et styles par défaut
- **Composants CSS réutilisables** - Cartes, boutons, badges, alertes
- **Composants JavaScript** - TopAppBar, BottomNavBar, Card
- **Logo partagé** - Fichier SVG centralisé
- **Manifest PWA** - Configuration mise à jour pour les PWAs

## 🎨 Identité Visuelle

### Palette de Couleurs

```
Primaire (Bleu SenColis):     #0046ad  - Confiance, actions principales
Secondaire (Orange):           #ff6b00  - CTA, statuts importants
Success (Vert):                #22c55e  - Statuts validés
Warning (Orange clair):        #f59e0b  - En attente, urgent
Surface (Fond clair):          #faf8ff  - Fond de page
```

### Typographie

- **Police:** Inter (sans-serif)
- **Titres:** Font-weight bold, tailles 18px - 48px
- **Corps:** 16px, gris sombre
- **Labels:** 14px, médium, gris secondaire

## 📁 Structure des Fichiers

```
sencolis_frontends/
├── shared/                        # Système de design partagé
│   ├── assets/
│   │   └── logo.svg              # Logo principal
│   ├── styles/
│   │   ├── tokens.css            # Variables CSS
│   │   ├── base.css              # Styles de base
│   │   └── components.css        # Composants CSS
│   ├── components/
│   │   ├── TopAppBar.js          # Barre d'en-tête
│   │   ├── BottomNavBar.js       # Navigation mobile
│   │   └── Card.js               # Conteneur de carte
│   ├── index.js                  # Export des composants
│   └── README.md                 # Documentation du système
├── web_client/                    # Site public
│   ├── index.html
│   ├── app.js
│   └── styles.css
├── pwa_relais/                    # App relais
│   ├── index.html
│   ├── app.js
│   ├── styles.css
│   ├── manifest.json
│   └── service-worker.js
└── pwa_livreur/                   # App livreur
    ├── index.html
    ├── app.js
    ├── styles.css
    ├── manifest.json
    └── service-worker.js
```

## 🚀 Intégration dans une Application

### Étape 1: Lier les Styles

Dans le `<head>` de votre `index.html`:

```html
<!-- Design System -->
<link rel="stylesheet" href="../shared/styles/tokens.css">
<link rel="stylesheet" href="../shared/styles/base.css">
<link rel="stylesheet" href="../shared/styles/components.css">

<!-- App Styles -->
<link rel="stylesheet" href="styles.css">
```

### Étape 2: Initialiser TopAppBar

Ajoutez un conteneur dans le HTML:

```html
<div id="app-header"></div>
```

Dans votre `app.js`:

```javascript
import TopAppBar from '../shared/components/TopAppBar.js';

// Initialiser
const topBar = new TopAppBar({
  logoSrc: '../shared/assets/logo.svg',
  title: 'SenColis - Relais',
  showProfile: true,
  showNotifications: true,
  onProfileClick: () => handleProfileClick(),
  onNotificationClick: () => handleNotifications()
});

// Monter
topBar.mount('#app-header');
```

### Étape 3: Initialiser BottomNavBar (PWAs uniquement)

Pour `pwa_relais` et `pwa_livreur`:

```html
<div id="app-nav"></div>
```

Dans votre `app.js`:

```javascript
import BottomNavBar from '../shared/components/BottomNavBar.js';

const navBar = new BottomNavBar({
  items: [
    { id: 'home', label: 'Accueil', icon: 'home' },
    { id: 'tracking', label: 'Suivi', icon: 'tracking' },
    { id: 'scan', label: 'Scanner', icon: 'scan' },
    { id: 'profile', label: 'Profil', icon: 'profile' }
  ],
  activeItem: 'home',
  onItemClick: (itemId) => navigateTo(itemId)
});

navBar.mount('#app-nav');
```

## 🎯 Utiliser les Tokens CSS

Dans votre `styles.css`:

```css
/* Couleurs */
.header {
  background-color: var(--color-primary);
  color: var(--color-text-light);
}

.card {
  background: var(--color-bg-white);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-sm);
}

/* Espacement */
.container {
  padding: var(--spacing-lg);
  margin-bottom: var(--spacing-xl);
}

.grid {
  display: grid;
  gap: var(--spacing-md);
}

/* Typographie */
h1 {
  font-size: var(--font-size-2xl);
  font-weight: var(--font-weight-bold);
  line-height: var(--line-height-tight);
}

/* Transitions */
.btn {
  transition: background-color var(--transition-fast),
              box-shadow var(--transition-fast);
}
```

## 🧩 Composants CSS Disponibles

### Boutons

```html
<button class="btn btn-primary">Primary</button>
<button class="btn btn-secondary">Secondary</button>
<button class="btn btn-success">Success</button>
<button class="btn btn-warning">Warning</button>
<button class="btn btn-ghost">Ghost</button>

<!-- Tailles -->
<button class="btn btn-primary btn-sm">Small</button>
<button class="btn btn-primary btn-lg">Large</button>

<!-- Blocs -->
<button class="btn btn-primary btn-block">Full Width</button>
```

### Cartes

```html
<div class="card">
  <div class="card-header">
    <h3 class="card-title">Titre</h3>
  </div>
  <div class="card-content">
    Contenu principal
  </div>
  <div class="card-footer">
    <button class="btn btn-primary">Action</button>
  </div>
</div>
```

### Badges et Statuts

```html
<!-- Badges -->
<span class="badge badge-success">Livré</span>
<span class="badge badge-warning">En cours</span>
<span class="badge badge-error">Erreur</span>
<span class="badge badge-info">Info</span>
```

### Alertes

```html
<div class="alert alert-success">Opération réussie ✓</div>
<div class="alert alert-warning">Attention requise ⚠</div>
<div class="alert alert-error">Erreur détectée ✗</div>
<div class="alert alert-info">Information ℹ</div>
```

### Formulaires

```html
<div class="form-group">
  <label for="email">Email</label>
  <input type="email" id="email" name="email" required>
  <div class="form-error">Email invalide</div>
</div>

<textarea placeholder="Message..."></textarea>
```

### Modales

```html
<div class="modal" id="myModal">
  <div class="modal-content">
    <div class="modal-header">Confirmation</div>
    <p>Êtes-vous sûr ?</p>
    <div class="modal-footer">
      <button class="btn btn-ghost">Annuler</button>
      <button class="btn btn-primary">Confirmer</button>
    </div>
  </div>
</div>
```

JavaScript:

```javascript
const modal = document.getElementById('myModal');
// Ouvrir
modal.classList.add('active');
// Fermer
modal.classList.remove('active');
```

## 📱 Responsive Design

Le système fournit des breakpoints mobiles:

```css
/* Mobile (par défaut) */
body {
  padding-bottom: 4.5rem; /* Espace pour la bottom nav */
}

/* Tablette et plus */
@media (min-width: 640px) {
  .grid-cols-2 {
    grid-template-columns: repeat(2, 1fr);
  }
}

/* Desktop */
@media (min-width: 1024px) {
  .grid-cols-3 {
    grid-template-columns: repeat(3, 1fr);
  }
}
```

## ♿ Accessibilité

Tous les composants incluent:
- Attributs `aria-label` sur les icônes
- Attributs `role` appropriés
- Contraste WCAG AA minimum
- Support navigation au clavier
- Support lecteur d'écran

## 📦 Manifests PWA

Les `manifest.json` ont été mis à jour avec:

```json
{
  "theme_color": "#0046ad",
  "background_color": "#faf8ff",
  "icons": [
    {
      "src": "../shared/assets/logo.svg",
      "sizes": "192x192 512x512",
      "type": "image/svg+xml",
      "purpose": "any maskable"
    }
  ]
}
```

## 🔄 Migration depuis l'Ancien Design

Si vous migrez d'un ancien design:

1. **Remplacez les couleurs:**
   - `#0e7c57` → `#0046ad` (Primaire)
   - `#1f5f8b` → `#0046ad` (Primaire)
   - Ajoutez `#ff6b00` pour les actions secondaires

2. **Mettez à jour les classes CSS:**
   - `.appbar` → `.top-app-bar`
   - `.brand` → `.top-app-bar-logo`
   - `.panel` → reste identique

3. **Lien les styles partagés:**
   - Ajoutez les 3 imports du design system

## 🛠️ Personnalisation

Pour personnaliser le design système sans le modifier:

1. **Redéfinir les tokens dans votre `styles.css`:**

```css
:root {
  --color-primary: #your-color;
  --color-secondary: #your-color;
}
```

2. **Ajouter des classes personnalisées:**

```css
.card.special {
  background: var(--color-secondary);
  border-color: var(--color-secondary);
}
```

3. **Créer des variantes de composants:**

```css
.btn.outlined {
  background: transparent;
  border: 2px solid var(--color-primary);
  color: var(--color-primary);
}
```

## 📚 Ressources

- [Design Tokens](../shared/styles/tokens.css)
- [Documentation Composants](../shared/README.md)
- [Index des Composants JS](../shared/index.js)

## 🤝 Support

Pour les questions ou améliorations, vérifiez:
1. Le fichier README dans `/shared`
2. Les commentaires dans les fichiers CSS/JS
3. La documentation SenColis principale
