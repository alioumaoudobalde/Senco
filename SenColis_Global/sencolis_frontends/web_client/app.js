const API_BASE = localStorage.getItem("sencolis_api") || "http://127.0.0.1:8000/api";
const loginForm = document.querySelector("#login-form");
const registerForm = document.querySelector("#register-form");
const parcelForm = document.querySelector("#parcel-form");
const trackForm = document.querySelector("#track-form");
const estimate = document.querySelector("#estimate");
const result = document.querySelector("#create-result");
const payButton = document.querySelector("#pay-button");
const accountStatus = document.querySelector("#account-status");
let currentParcel = null;

function token() {
  return localStorage.getItem("sencolis_token") || "";
}

function setToken(value) {
  localStorage.setItem("sencolis_token", value);
}

function price() {
  const weight = Number(document.querySelector("#weight").value || 0);
  const value = Number(document.querySelector("#value").value || 0);
  return Math.round(1000 + weight * 500 + value * 0.01);
}

function renderPrice() {
  estimate.textContent = `${price().toLocaleString("fr-FR")} XOF`;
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
  return Object.entries(data)
    .map(([key, value]) => `${key}: ${Array.isArray(value) ? value.join(", ") : value}`)
    .join(" | ");
}

async function refreshAccount() {
  if (!token()) {
    accountStatus.textContent = "Connectez-vous pour expedier un colis.";
    parcelForm.querySelector("button[type='submit']").disabled = true;
    return;
  }
  try {
    const me = await api("/auth/me/");
    accountStatus.textContent = `Connecte: ${me.full_name} (${me.email})`;
    parcelForm.querySelector("button[type='submit']").disabled = false;
  } catch {
    localStorage.removeItem("sencolis_token");
    accountStatus.textContent = "Session expiree. Reconnectez-vous.";
    parcelForm.querySelector("button[type='submit']").disabled = true;
  }
}

loginForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  accountStatus.textContent = "Connexion...";
  try {
    const credentials = Object.fromEntries(new FormData(loginForm));
    const data = await api("/auth/token/", { method: "POST", body: JSON.stringify(credentials) });
    setToken(data.access);
    await refreshAccount();
  } catch (error) {
    accountStatus.textContent = `Connexion impossible: ${error.message}`;
  }
});

registerForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  accountStatus.textContent = "Creation du compte...";
  try {
    const account = Object.fromEntries(new FormData(registerForm));
    await api("/auth/register/", { method: "POST", body: JSON.stringify(account) });
    const data = await api("/auth/token/", {
      method: "POST",
      body: JSON.stringify({ email: account.email, password: account.password }),
    });
    setToken(data.access);
    await refreshAccount();
  } catch (error) {
    accountStatus.textContent = `Inscription impossible: ${error.message}`;
  }
});

document.querySelectorAll("#weight,#value").forEach((field) => field.addEventListener("input", renderPrice));

parcelForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = Object.fromEntries(new FormData(parcelForm));
  data.weight = Number(data.weight).toFixed(2);
  data.value = Number(data.value || 0).toFixed(2);
  result.textContent = "Creation en cours...";
  try {
    currentParcel = await api("/client/parcels/", { method: "POST", body: JSON.stringify(data) });
    result.innerHTML = `Colis cree: <strong>${currentParcel.tracking_number}</strong>`;
    payButton.disabled = false;
  } catch (error) {
    result.textContent = `Erreur: ${error.message}`;
  }
});

payButton.addEventListener("click", async () => {
  if (!currentParcel) return;
  result.textContent = "Simulation paiement...";
  try {
    await api("/webhooks/payment/", {
      method: "POST",
      body: JSON.stringify({
        tracking_number: currentParcel.tracking_number,
        amount: price(),
        method: "WAVE",
        transaction_id: `DEMO-${Date.now()}`,
      }),
    });
    result.textContent = `Paiement confirme pour ${currentParcel.tracking_number}`;
  } catch (error) {
    result.textContent = `Erreur paiement: ${error.message}`;
  }
});

trackForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const tracking = new FormData(trackForm).get("tracking").trim();
  const card = document.querySelector("#tracking-card");
  card.textContent = "Recherche...";
  try {
    const parcel = await api(`/parcels/track/${tracking}/`);
    card.innerHTML = `
      <p><strong>${parcel.tracking_number}</strong></p>
      <p>Statut: <span class="status">${parcel.status_name}</span></p>
      <p>Paiement: ${parcel.payment_status}</p>
    `;
  } catch (error) {
    card.textContent = `Introuvable: ${error.message}`;
  }
});

renderPrice();
refreshAccount();
