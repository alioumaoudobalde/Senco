const API_BASE = localStorage.getItem("sencolis_api") || "http://127.0.0.1:8000/api";
const state = { user: null, stream: null };

const loginView = document.querySelector("#login-view");
const dashboardView = document.querySelector("#dashboard-view");
const loginForm = document.querySelector("#login-form");
const trackingInput = document.querySelector("#tracking");
const pinInput = document.querySelector("#pin");
const video = document.querySelector("#camera");

function token() {
  return localStorage.getItem("relay_token") || "";
}

function setToken(value) {
  localStorage.setItem("relay_token", value);
}

function clearToken() {
  localStorage.removeItem("relay_token");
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
}

async function refreshSession() {
  if (!token()) {
    setSessionVisible(false);
    return;
  }
  try {
    state.user = await api("/auth/me/");
    if (!["relay", "admin"].includes(state.user.role_name)) {
      throw new Error("Ce compte n'est pas autorisé pour l'application relais.");
    }
    document.querySelector("#agent-name").textContent = state.user.full_name;
    setSessionVisible(true);
    await refreshCommissions();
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

async function findParcel() {
  const tracking = trackingInput.value.trim();
  if (!tracking) throw new Error("Saisissez ou scannez un numéro de suivi.");
  return api(`/parcels/track/${tracking}/`);
}

function renderParcel(parcel) {
  document.querySelector("#parcel-card").innerHTML = `
    <strong>${parcel.tracking_number}</strong>
    <span class="status-pill">${parcel.status_name}</span>
    <p>Paiement: ${parcel.payment_status}</p>
  `;
}

async function lookupParcel() {
  showMessage("#message", "Recherche...");
  try {
    const parcel = await findParcel();
    renderParcel(parcel);
    showMessage("#message", "Colis trouvé.");
  } catch (error) {
    showMessage("#message", error.message, true);
  }
}

async function depositParcel() {
  showMessage("#message", "Validation du dépôt...");
  try {
    const parcel = await findParcel();
    await api(`/parcels/${parcel.id}/deposit/`, { method: "POST", body: "{}" });
    renderParcel(await api(`/parcels/track/${parcel.tracking_number}/`));
    showMessage("#message", "Dépôt validé.");
  } catch (error) {
    showMessage("#message", error.message, true);
  }
}

async function deliverParcel() {
  showMessage("#message", "Validation du retrait...");
  try {
    const tracking = trackingInput.value.trim();
    const pin = pinInput.value.trim();
    if (!tracking || !pin) throw new Error("Numéro de suivi et PIN requis.");
    await api("/relay/deliver-with-pin/", {
      method: "POST",
      body: JSON.stringify({ tracking_number: tracking, pin }),
    });
    pinInput.value = "";
    renderParcel(await api(`/parcels/track/${tracking}/`));
    showMessage("#message", "Colis livré. Commission générée.");
    await refreshCommissions();
  } catch (error) {
    showMessage("#message", error.message, true);
  }
}

async function refreshCommissions() {
  const data = await api("/commissions/summary/");
  document.querySelector("#commission-total").textContent = `${Number(data.total).toLocaleString("fr-FR")} XOF`;
  document.querySelector("#commission-list").innerHTML = data.items.map((item) => `
    <article class="list-item">
      <strong>${item.tracking_number}</strong>
      <p>${Number(item.amount).toLocaleString("fr-FR")} XOF - ${item.status}</p>
    </article>
  `).join("") || "<p>Aucune commission pour le moment.</p>";
}

async function startScan() {
  if (!("BarcodeDetector" in window)) {
    showMessage("#message", "Scanner indisponible sur ce navigateur. Saisie manuelle activée.", true);
    return;
  }
  try {
    state.stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" } });
    video.hidden = false;
    video.srcObject = state.stream;
    await video.play();
    const detector = new BarcodeDetector({ formats: ["qr_code", "code_128", "ean_13"] });
    const tick = async () => {
      if (!state.stream) return;
      const codes = await detector.detect(video).catch(() => []);
      if (codes.length) {
        trackingInput.value = codes[0].rawValue;
        stopScan();
        await lookupParcel();
        return;
      }
      requestAnimationFrame(tick);
    };
    tick();
  } catch (error) {
    showMessage("#message", `Caméra indisponible: ${error.message}`, true);
  }
}

function stopScan() {
  if (state.stream) {
    state.stream.getTracks().forEach((track) => track.stop());
    state.stream = null;
  }
  video.hidden = true;
}

loginForm.addEventListener("submit", login);
document.querySelector("#logout").addEventListener("click", () => {
  stopScan();
  clearToken();
  state.user = null;
  setSessionVisible(false);
});
document.querySelector("#start-scan").addEventListener("click", startScan);
document.querySelector("#lookup").addEventListener("click", lookupParcel);
document.querySelector("#deposit").addEventListener("click", depositParcel);
document.querySelector("#deliver").addEventListener("click", deliverParcel);
document.querySelector("#refresh-commissions").addEventListener("click", refreshCommissions);
window.addEventListener("online", () => document.querySelector("#network").textContent = "Online");
window.addEventListener("offline", () => document.querySelector("#network").textContent = "Offline");
if ("serviceWorker" in navigator) navigator.serviceWorker.register("service-worker.js");
refreshSession();
