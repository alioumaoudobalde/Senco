const API_BASE = localStorage.getItem("sencolis_api") || "http://127.0.0.1:8000/api";
const email = document.querySelector("#email");
const password = document.querySelector("#password");
const missions = document.querySelector("#missions");
const message = document.querySelector("#message");

async function api(path, options = {}) {
  const token = localStorage.getItem("courier_token") || "";
  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(options.headers || {}),
    },
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(JSON.stringify(data));
  return data;
}

document.querySelector("#login").addEventListener("click", async () => {
  message.textContent = "Connexion...";
  try {
    const response = await fetch(`${API_BASE}/auth/token/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email: email.value.trim(), password: password.value }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(JSON.stringify(data));
    localStorage.setItem("courier_token", data.access);
    message.textContent = "Connecte.";
    loadMissions();
  } catch (error) {
    message.textContent = `Connexion impossible: ${error.message}`;
  }
});

function render(items) {
  missions.innerHTML = items.map((mission) => `
    <article class="mission">
      <h2>${mission.tracking_number}</h2>
      <p>Type: ${mission.type}</p>
      <p>Statut mission: ${mission.status}</p>
      <p>De ${mission.from_location_name || mission.from_location} vers ${mission.to_location_name || mission.to_location}</p>
      <div class="buttons">
        <button data-parcel="${mission.parcel}" data-action="transit">Confirmer collecte</button>
        <button data-parcel="${mission.parcel}" data-action="arrive">Confirmer livraison</button>
      </div>
    </article>
  `).join("") || "<p>Aucune mission assignee.</p>";
}

async function loadMissions() {
  message.textContent = "Chargement...";
  try {
    const data = await api("/deliveries/mine/");
    render(data);
    message.textContent = `${data.length} mission(s).`;
  } catch (error) {
    message.textContent = `Erreur: ${error.message}`;
  }
}

document.querySelector("#load").addEventListener("click", loadMissions);

missions.addEventListener("click", async (event) => {
  if (!event.target.matches("button")) return;
  message.textContent = "Mise a jour...";
  try {
    await api(`/parcels/${event.target.dataset.parcel}/${event.target.dataset.action}/`, { method: "POST", body: "{}" });
    await loadMissions();
  } catch (error) {
    message.textContent = `Erreur: ${error.message}`;
  }
});

document.querySelector("#locate").addEventListener("click", () => {
  navigator.geolocation.getCurrentPosition(
    (pos) => {
      document.querySelector("#position").textContent =
        `Position: ${pos.coords.latitude.toFixed(5)}, ${pos.coords.longitude.toFixed(5)}`;
    },
    () => {
      document.querySelector("#position").textContent = "Geolocalisation indisponible.";
    },
    { enableHighAccuracy: true, timeout: 8000 },
  );
});

if ("serviceWorker" in navigator) navigator.serviceWorker.register("service-worker.js");
