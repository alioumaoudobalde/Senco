const API_BASE = localStorage.getItem("sencolis_api") || "http://127.0.0.1:8000/api";
const email = document.querySelector("#email");
const password = document.querySelector("#password");
const relayId = document.querySelector("#relay-id");
const tracking = document.querySelector("#tracking");
const message = document.querySelector("#message");
const video = document.querySelector("#camera");
let stream = null;

relayId.value = localStorage.getItem("relay_id") || "";

async function api(path, options = {}) {
  localStorage.setItem("relay_id", relayId.value.trim());
  const token = localStorage.getItem("relay_token") || "";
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
    localStorage.setItem("relay_token", data.access);
    message.textContent = "Connecte.";
    refreshCommissions();
  } catch (error) {
    message.textContent = `Connexion impossible: ${error.message}`;
  }
});

async function parcelByTracking() {
  return api(`/parcels/track/${tracking.value.trim()}/`);
}

async function refreshCommissions() {
  if (!relayId.value) return;
  const data = await api(`/commissions/summary/?relay_id=${relayId.value}`);
  document.querySelector("#commission-total").textContent = `${Number(data.total).toLocaleString("fr-FR")} XOF`;
  document.querySelector("#commission-list").innerHTML = data.items.map((item) => (
    `<div class="commission-item">${item.tracking_number} - ${item.amount} XOF - ${item.status}</div>`
  )).join("");
}

async function startScan() {
  if (!("BarcodeDetector" in window)) {
    message.textContent = "BarcodeDetector indisponible, saisie manuelle active.";
    return;
  }
  stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" } });
  video.srcObject = stream;
  await video.play();
  const detector = new BarcodeDetector({ formats: ["qr_code", "code_128", "ean_13"] });
  const tick = async () => {
    if (!stream) return;
    const codes = await detector.detect(video).catch(() => []);
    if (codes.length) {
      tracking.value = codes[0].rawValue;
      message.textContent = `Code detecte: ${tracking.value}`;
      stream.getTracks().forEach((track) => track.stop());
      stream = null;
      return;
    }
    requestAnimationFrame(tick);
  };
  tick();
}

document.querySelector("#start-scan").addEventListener("click", startScan);

document.querySelector(".actions").addEventListener("click", async (event) => {
  if (!event.target.matches("button")) return;
  message.textContent = "Traitement...";
  try {
    const parcel = await parcelByTracking();
    const action = event.target.dataset.action;
    if (action === "deliver") {
      await api("/relay/deliver-with-pin/", {
        method: "POST",
        body: JSON.stringify({ tracking_number: tracking.value.trim(), relay_id: relayId.value, pin: document.querySelector("#pin").value }),
      });
    } else {
      await api(`/parcels/${parcel.id}/${action}/`, { method: "POST", body: "{}" });
    }
    message.textContent = "Operation validee.";
    refreshCommissions();
  } catch (error) {
    message.textContent = `Erreur: ${error.message}`;
  }
});

window.addEventListener("online", () => document.querySelector("#network").textContent = "Online");
window.addEventListener("offline", () => document.querySelector("#network").textContent = "Offline");
if ("serviceWorker" in navigator) navigator.serviceWorker.register("service-worker.js");
refreshCommissions();
