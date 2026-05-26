const API_BASE = localStorage.getItem("sencolis_api") || "http://127.0.0.1:8000/api";
const state = {
  user: null,
  currentParcel: null,
};

const pages = document.querySelectorAll("[data-page]");
const authForms = document.querySelectorAll("[data-auth-form]");
const navLinks = document.querySelectorAll("[data-route]");
const authLinks = document.querySelectorAll("[data-auth-link]");
const loginForm = document.querySelector("#login-form");
const registerForm = document.querySelector("#register-form");
const parcelForm = document.querySelector("#parcel-form");
const trackForm = document.querySelector("#track-form");
const relayForm = document.querySelector("#relay-form");

function token() {
  return localStorage.getItem("sencolis_token") || "";
}

function setToken(value) {
  localStorage.setItem("sencolis_token", value);
}

function clearToken() {
  localStorage.removeItem("sencolis_token");
}

async function api(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(token() ? { Authorization: `Bearer ${token()}` } : {}),
      ...(options.headers || {}),
    },
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(readableError(data));
  return data;
}

function readableError(data) {
  if (!data || typeof data !== "object") return "Une erreur est survenue.";
  if (data.detail) return data.detail;
  return Object.entries(data)
    .map(([key, value]) => `${key}: ${Array.isArray(value) ? value.join(", ") : value}`)
    .join(" | ");
}

function showMessage(selector, text, isError = false) {
  const node = document.querySelector(selector);
  node.textContent = text;
  node.classList.toggle("error", isError);
}

function routeTo(page) {
  const knownPages = new Set(["home", "tracking", "dashboard", "auth-login", "auth-register"]);
  if (!knownPages.has(page)) page = "home";
  if (state.user && (page === "auth-login" || page === "auth-register")) page = "dashboard";
  const target = page === "auth-login" || page === "auth-register" ? "auth" : page;
  pages.forEach((section) => {
    section.hidden = section.dataset.page !== target;
  });
  navLinks.forEach((link) => link.classList.toggle("active", link.dataset.route === page || link.hash === `#${page}`));
  if (page === "auth-login" || page === "auth-register") {
    showAuthForm(page === "auth-register" ? "register" : "login");
  }
  if (page === "dashboard") renderDashboard();
  window.location.hash = page;
}

function showAuthForm(type) {
  authForms.forEach((form) => {
    form.hidden = form.dataset.authForm !== type;
  });
  document.querySelector("#auth-title").textContent = type === "register" ? "Créer un compte" : "Connexion";
  showMessage("#auth-message", "");
}

function normalizeRole(role) {
  return role || "expeditor";
}

function roleLabel(role) {
  return {
    expeditor: "Client",
    relay: "Point relais",
    courier: "Livreur",
    admin: "Administration",
    recipient: "Destinataire",
  }[role] || "Utilisateur";
}

function updateChrome() {
  const loggedIn = Boolean(state.user);
  document.querySelector("#open-login").hidden = loggedIn;
  document.querySelector("#open-register").hidden = loggedIn;
  document.querySelector("#logout").hidden = !loggedIn;
  authLinks.forEach((link) => {
    link.hidden = !loggedIn;
  });
}

async function refreshSession() {
  if (!token()) {
    state.user = null;
    updateChrome();
    return null;
  }
  try {
    state.user = await api("/auth/me/");
    updateChrome();
    return state.user;
  } catch {
    clearToken();
    state.user = null;
    updateChrome();
    return null;
  }
}

async function afterLogin() {
  await refreshSession();
  routeTo("dashboard");
}

function dashboardName(role) {
  return role === "relay" ? "dashboard-relay" : role === "courier" ? "dashboard-courier" : "dashboard-client";
}

async function renderDashboard() {
  if (!state.user) {
    routeTo("auth-login");
    return;
  }
  const role = normalizeRole(state.user.role_name);
  document.querySelector("#dashboard-role").textContent = roleLabel(role);
  document.querySelector("#dashboard-title").textContent = {
    relay: "Gestion des dépôts et retraits",
    courier: "Missions de livraison",
    admin: "Vue opérationnelle",
    expeditor: "Mes expéditions",
    recipient: "Mes réceptions",
  }[role] || "Tableau de bord";
  document.querySelector("#account-status").textContent = `${state.user.full_name} - ${state.user.email}`;
  document.querySelectorAll("[data-dashboard]").forEach((section) => {
    section.hidden = section.dataset.dashboard !== (role === "relay" ? "relay" : role === "courier" ? "courier" : "expeditor");
  });
  if (role === "relay") await loadCommissions();
  if (role === "courier") await loadMissions();
  if (!["relay", "courier"].includes(role)) await loadClientParcels();
}

function price() {
  const weight = Number(document.querySelector("#weight")?.value || 0);
  const value = Number(document.querySelector("#value")?.value || 0);
  return Math.round(1000 + weight * 500 + value * 0.01);
}

function renderPrice() {
  const estimate = document.querySelector("#estimate");
  if (estimate) estimate.textContent = `${price().toLocaleString("fr-FR")} XOF`;
}

async function loadClientParcels() {
  const container = document.querySelector("#client-parcels");
  container.innerHTML = "<p>Chargement...</p>";
  try {
    const parcels = await api("/parcels/");
    container.innerHTML = parcels.map((parcel) => `
      <article class="list-item">
        <strong>${parcel.tracking_number}</strong>
        <span><span class="status-pill">${parcel.status_name}</span></span>
        <p>Paiement: ${parcel.payment_status} - Valeur: ${Number(parcel.value).toLocaleString("fr-FR")} XOF</p>
      </article>
    `).join("") || "<p>Aucun colis pour le moment.</p>";
  } catch (error) {
    container.innerHTML = `<p>${error.message}</p>`;
  }
}

async function loadCommissions() {
  const list = document.querySelector("#commission-list");
  list.innerHTML = "<p>Chargement...</p>";
  try {
    const data = await api("/commissions/summary/");
    document.querySelector("#commission-total").textContent = `${Number(data.total).toLocaleString("fr-FR")} XOF`;
    list.innerHTML = data.items.map((item) => `
      <article class="list-item">
        <strong>${item.tracking_number}</strong>
        <p>${Number(item.amount).toLocaleString("fr-FR")} XOF - ${item.status}</p>
      </article>
    `).join("") || "<p>Aucune commission pour le moment.</p>";
  } catch (error) {
    list.innerHTML = `<p>${error.message}</p>`;
  }
}

async function loadMissions() {
  const list = document.querySelector("#missions");
  list.innerHTML = "<p>Chargement...</p>";
  try {
    const missions = await api("/deliveries/mine/");
    list.innerHTML = missions.map((mission) => `
      <article class="list-item">
        <strong>${mission.tracking_number}</strong>
        <span>${mission.from_location_name || mission.from_location} vers ${mission.to_location_name || mission.to_location}</span>
        <p>Mission: ${mission.status} - Type: ${mission.type}</p>
        <div class="list-actions">
          <button data-courier-action="transit" data-parcel="${mission.parcel}" type="button">Collecté</button>
          <button data-courier-action="arrive" data-parcel="${mission.parcel}" type="button">Arrivé relais</button>
        </div>
      </article>
    `).join("") || "<p>Aucune mission assignée.</p>";
  } catch (error) {
    list.innerHTML = `<p>${error.message}</p>`;
  }
}

document.querySelector("#open-login").addEventListener("click", () => routeTo("auth-login"));
document.querySelector("#open-register").addEventListener("click", () => routeTo("auth-register"));
document.querySelector("#logout").addEventListener("click", () => {
  clearToken();
  state.user = null;
  updateChrome();
  routeTo("home");
});

document.querySelectorAll("[data-route]").forEach((node) => {
  node.addEventListener("click", (event) => {
    const page = node.dataset.route;
    if (!page) return;
    event.preventDefault();
    routeTo(page);
  });
});

loginForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  showMessage("#auth-message", "Connexion...");
  try {
    const credentials = Object.fromEntries(new FormData(loginForm));
    const data = await api("/auth/token/", { method: "POST", body: JSON.stringify(credentials) });
    setToken(data.access);
    await afterLogin();
  } catch (error) {
    showMessage("#auth-message", `Connexion impossible: ${error.message}`, true);
  }
});

registerForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  showMessage("#auth-message", "Création du compte...");
  try {
    const account = Object.fromEntries(new FormData(registerForm));
    await api("/auth/register/", { method: "POST", body: JSON.stringify(account) });
    const data = await api("/auth/token/", {
      method: "POST",
      body: JSON.stringify({ email: account.email, password: account.password }),
    });
    setToken(data.access);
    await afterLogin();
  } catch (error) {
    showMessage("#auth-message", `Inscription impossible: ${error.message}`, true);
  }
});

document.querySelectorAll("#weight,#value").forEach((field) => field.addEventListener("input", renderPrice));

parcelForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  showMessage("#create-result", "Création du colis...");
  try {
    const data = Object.fromEntries(new FormData(parcelForm));
    data.weight = Number(data.weight).toFixed(2);
    data.value = Number(data.value || 0).toFixed(2);
    state.currentParcel = await api("/client/parcels/", { method: "POST", body: JSON.stringify(data) });
    showMessage("#create-result", `Colis créé: ${state.currentParcel.tracking_number}`);
    document.querySelector("#pay-button").disabled = false;
    await loadClientParcels();
  } catch (error) {
    showMessage("#create-result", `Erreur: ${error.message}`, true);
  }
});

document.querySelector("#pay-button").addEventListener("click", async () => {
  if (!state.currentParcel) return;
  showMessage("#create-result", "Paiement en cours...");
  try {
    await api("/webhooks/payment/", {
      method: "POST",
      body: JSON.stringify({
        tracking_number: state.currentParcel.tracking_number,
        amount: price(),
        method: "WAVE",
        transaction_id: `WEB-${Date.now()}`,
      }),
    });
    showMessage("#create-result", `Paiement confirmé pour ${state.currentParcel.tracking_number}`);
    await loadClientParcels();
  } catch (error) {
    showMessage("#create-result", `Paiement impossible: ${error.message}`, true);
  }
});

trackForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const tracking = new FormData(trackForm).get("tracking").trim();
  const card = document.querySelector("#tracking-card");
  card.innerHTML = "<p>Recherche...</p>";
  try {
    const parcel = await api(`/parcels/track/${tracking}/`);
    card.innerHTML = `
      <article class="list-item">
        <strong>${parcel.tracking_number}</strong>
        <span><span class="status-pill">${parcel.status_name}</span></span>
        <p>Paiement: ${parcel.payment_status}</p>
      </article>
    `;
  } catch (error) {
    card.innerHTML = `<p>${error.message}</p>`;
  }
});

document.querySelector("[data-relay-action='deposit']").addEventListener("click", async () => {
  const trackingNumber = new FormData(relayForm).get("tracking_number").trim();
  showMessage("#relay-message", "Validation du dépôt...");
  try {
    const parcel = await api(`/parcels/track/${trackingNumber}/`);
    await api(`/parcels/${parcel.id}/deposit/`, { method: "POST", body: "{}" });
    showMessage("#relay-message", "Dépôt validé.");
  } catch (error) {
    showMessage("#relay-message", `Erreur: ${error.message}`, true);
  }
});

relayForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = Object.fromEntries(new FormData(relayForm));
  showMessage("#relay-message", "Validation du retrait...");
  try {
    await api("/relay/deliver-with-pin/", { method: "POST", body: JSON.stringify(data) });
    showMessage("#relay-message", "Colis livré, commission générée.");
    await loadCommissions();
  } catch (error) {
    showMessage("#relay-message", `Erreur: ${error.message}`, true);
  }
});

document.querySelector("#load-missions").addEventListener("click", loadMissions);
document.querySelector("#missions").addEventListener("click", async (event) => {
  const button = event.target.closest("[data-courier-action]");
  if (!button) return;
  showMessage("#courier-message", "Mise à jour...");
  try {
    await api(`/parcels/${button.dataset.parcel}/${button.dataset.courierAction}/`, { method: "POST", body: "{}" });
    showMessage("#courier-message", "Mission mise à jour.");
    await loadMissions();
  } catch (error) {
    showMessage("#courier-message", `Erreur: ${error.message}`, true);
  }
});

renderPrice();
await refreshSession();
const initial = window.location.hash.replace("#", "") || "home";
routeTo(state.user && initial === "home" ? "dashboard" : initial);
