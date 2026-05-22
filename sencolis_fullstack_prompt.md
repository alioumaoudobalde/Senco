# Prompt de Développement Full Stack : Système SenColis (MVP)

Vous êtes un ingénieur logiciel principal full-stack. Votre tâche est de développer le MVP de la plateforme **SenColis**, une solution logistique de livraison de colis au Sénégal.
Le projet suit une architecture strictement découplée (Monorepo) : un Backend API robuste (Django REST Framework) et des applications Frontend légères et progressives (Vanilla HTML/CSS/JS + PWA).

Ce document sert de spécification technique exhaustive.

---

## PARTIE 1 : ARCHITECTURE GLOBALE ET MONOREPO

Le projet doit respecter la structure de dossiers suivante :
```text
SenColis_Global/
├── sencolis_backend/            (API Django)
└── sencolis_frontends/          (Interfaces Web & PWA)
    ├── web_client/              (Site public - Expéditeurs)
    ├── pwa_relais/              (App Relais - Installable)
    └── pwa_livreur/             (App Livreur - Installable)
```

---

## PARTIE 2 : SPÉCIFICATIONS DU BACKEND (Django REST Framework)

### 2.1. Pile Technique
* **Framework :** Django avec Django REST Framework (DRF).
* **Base de données :** PostgreSQL.
* **Sécurité :** JWT (JSON Web Tokens) via `djangorestframework-simplejwt`.
* **Asynchronisme :** Celery + Redis (pour l'envoi de SMS et webhooks).

### 2.2. Schéma de la Base de Données (10 Tables)
Implémentez exactement ces modèles avec relations :
1. **`roles`** : id, name, description.
2. **`users`** : id, full_name, email, phone, password, role_id (FK), status, created_at.
3. **`profiles`** : id, user_id (FK O2O), photo, address, cni_number, created_at.
4. **`locations`** : id, name, type, parent_id (FK), latitude, longitude.
5. **`relay_points`** : id, name, owner_id (FK), phone, region, city, area, address_note, latitude, longitude, status.
6. **`parcel_status`** : id, name, description, order.
7. **`parcels`** : id, tracking_number, expeditor_id (FK), recipient_id (FK), type, weight, description, value, status_id (FK), payment_status.
8. **`deliveries`** : id, parcel_id (FK), courier_id (FK), type, from_location_id, to_location_id, status.
9. **`payments`** : id, parcel_id (FK), amount, currency, method, transaction_id, status.
10. **`commissions`** : id, parcel_id (FK), relay_id (FK), amount, status.

### 2.3. Cycle de Vie du Colis (Machine à états)
* **CREE** -> **PAYE** (via webhook Wave/Orange Money) -> **DEPOSE_EN_RELAIS** (Scan PWA Relais) -> **EN_TRANSIT** (Scan PWA Livreur) -> **ARRIVE_EN_RELAIS** (Déclenche un SMS via Africa's Talking avec Code PIN) -> **LIVRE** (Validation du PIN par le Relais final et génération de la commission).

---

## PARTIE 3 : SPÉCIFICATIONS DU FRONTEND (Vanilla JS / HTML / CSS / PWA)

Les applications frontends ne doivent utiliser aucun framework lourd (pas de React/Vue), mais du **Vanilla JavaScript** pur pour garantir des performances optimales sur mobile.

### 3.1. Structure d'une PWA (Progressive Web App)
Pour `pwa_relais` et `pwa_livreur`, vous devez implémenter les standards PWA :
* **`manifest.json`** : Configuration pour rendre l'application installable sur l'écran d'accueil (nom, couleurs de thème, icônes 192x192 et 512x512, `display: standalone`).
* **`service-worker.js`** : Script pour gérer la mise en cache des assets statiques (CSS/JS/Images) via l'API Cache Storage, permettant à l'application de s'ouvrir même sans connexion internet (Offline-first).

### 3.2. Communication avec l'API
* Tous les appels réseau doivent être faits avec l'API native `fetch()`.
* Les requêtes vers le backend (ex: connexion) doivent récupérer le token JWT et le stocker sécuritairement (ex: `localStorage` ou `sessionStorage`).
* Toutes les requêtes ultérieures (Création de colis, Scan) doivent inclure le header : `Authorization: Bearer <token>`.

### 3.3. Fonctionnalités Clés par Application
* **`web_client`** : Formulaire de création de colis, estimation de prix, intégration du bouton de paiement (Wave/Orange Money), suivi de colis par numéro de tracking.
* **`pwa_relais`** : Scan de QR code/Code-barres (via l'API native de la caméra ou une librairie légère JS), interface de validation de dépôt/retrait avec saisie du code PIN, tableau de bord des commissions.
* **`pwa_livreur`** : Liste des missions géolocalisées, bouton de confirmation de collecte et de livraison.

---

## Directives pour l'IA
Lorsque vous générez du code à partir de ce prompt, précisez toujours dans quel dossier (`sencolis_backend/` ou `sencolis_frontends/...`) le fichier doit être créé. Pour le backend, privilégiez les vues basées sur les classes DRF. Pour le frontend, générez un code modulaire, asynchrone (`async/await`) et responsive (CSS Grid/Flexbox).
