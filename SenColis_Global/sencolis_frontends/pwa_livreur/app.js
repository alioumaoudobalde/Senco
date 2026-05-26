const API_BASE = localStorage.getItem("sencolis_api") || "http://127.0.0.1:8000/api";
const state = { user: null };

const loginView = document.querySelector("#login-view");
const dashboardView = document.querySelector("#dashboard-view");
const loginForm = document.querySelector("#login-form");
const missions = document.querySelector("#missions");

function token() {
  return localStorage.getItem("courier_token") || "";
}

function setToken(value) {
  localStorage.setItem("courier_token", value);
}

function clearToken() {
  localStorage.removeItem("courier_token");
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
  if (data?.detail) return data.detail;
  if (!data || typeof data !== "object") return "Une erreur est survenue.";
  return Object.entries(data).map(([key, value]) => `${key}: ${Array.isArray(value) ? value.join(", ") : value}`).join(" | ");
}

function showMessage(selector, text, isError = false) {
  const node = document.querySelector(selector);
  node.textContent = text;
  node.classList.toggle("error", isError);
}

function setSessionVisible(isLoggedIn) {
  loginView.hidden = isLoggedIn;
  dashboardView.hidden = !isLoggedIn;
  document.querySelector("#logout").hidden = !isLoggedIn;
  document.querySelector("#locate").hidden = !isLoggedIn;
}

async function refreshSession() {
  if (!token()) {
    setSessionVisible(false);
    return;
  }
  try {
    state.user = await api("/auth/me/");
    if (!["courier", "admin"].includes(state.user.role_name)) {
      throw new Error("Ce compte n'est pas autorisé pour l'application livreur.");
    }
    document.querySelector("#courier-name").textContent = state.user.full_name;
    setSessionVisible(true);
    await loadMissions();
  } catch (error) {
    clearToken();
    setSessionVisible(false);
    showMessage("#login-message", error.message, true);
  }
}

async function login(event) {
  event.preventDefault();
  showMessage("#login-message", "Connexion...");
  const payload = Object.fromEntries(new FormData(loginForm));
  try {
    const data = await fetch(`${API_BASE}/auth/token/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }).then(async (response) => {
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(readableError(body));
      return body;
    });
    setToken(data.access);
    loginForm.reset();
    showMessage("#login-message", "");
    await refreshSession();
  } catch (error) {
    showMessage("#login-message", `Connexion impossible: ${error.message}`, true);
  }
}

function renderMissions(items) {
  document.querySelector("#mission-count").textContent = items.length;
  missions.innerHTML = items.map((mission) => `
    <article class="mission">
      <div class="mission-head">
        <div>
          <h3>${mission.tracking_number}</h3>
          <p>${mission.from_location_name || mission.from_location} vers ${mission.to_location_name || mission.to_location}</p>
        </div>
        <span class="status-pill">${mission.status}</span>
      </div>
      <p>Type de trajet: ${mission.type}</p>
      <div class="buttons">
        <button data-parcel="${mission.parcel}" data-action="transit" type="button">Confirmer collecte</button>
        <button data-parcel="${mission.parcel}" data-action="arrive" type="button">Arrivé au relais</button>
      </div>
    </article>
  `).join("") || "<p>Aucune mission assignée pour le moment.</p>";
}

async function loadMissions() {
  showMessage("#message", "Chargement des missions...");
  try {
    const data = await api("/deliveries/mine/");
    renderMissions(data);
    showMessage("#message", `${data.length} mission(s) chargée(s).`);
  } catch (error) {
    showMessage("#message", error.message, true);
  }
}

async function updateParcel(action, parcelId) {
  showMessage("#message", "Mise à jour de la mission...");
  try {
    await api(`/parcels/${parcelId}/${action}/`, { method: "POST", body: "{}" });
    showMessage("#message", "Mission mise à jour.");
    await loadMissions();
  } catch (error) {
    showMessage("#message", error.message, true);
  }
}

function locate() {
  showMessage("#position", "Recherche de position...");
  navigator.geolocation.getCurrentPosition(
    (pos) => {
      showMessage("#position", `Position: ${pos.coords.latitude.toFixed(5)}, ${pos.coords.longitude.toFixed(5)}`);
    },
    () => showMessage("#position", "Géolocalisation indisponible.", true),
    { enableHighAccuracy: true, timeout: 8000 },
  );
}

loginForm.addEventListener("submit", login);
document.querySelector("#logout").addEventListener("click", () => {
  clearToken();
  state.user = null;
  missions.innerHTML = "";
  setSessionVisible(false);
});
document.querySelector("#load").addEventListener("click", loadMissions);
document.querySelector("#locate").addEventListener("click", locate);
missions.addEventListener("click", (event) => {
  const button = event.target.closest("[data-action]");
  if (!button) return;
  updateParcel(button.dataset.action, button.dataset.parcel);
});
if ("serviceWorker" in navigator) navigator.serviceWorker.register("service-worker.js");
refreshSession();
