//main.js
import { createApp } from "vue";
import App from "./App.vue";
import router from "./router";
import store from "./store";

// ---- Mount the Vue App ----
const app = createApp(App);
app.use(store);
app.use(router);
app.mount("#app");

// ---- Push Notification Registration ----
async function registerServiceWorkerAndSubscribe() {
  if (!("serviceWorker" in navigator) || !("PushManager" in window)) {
    console.warn("❌ Push notifications not supported in this browser");
    return;
  }

  try {
    // 1️⃣ Register Service Worker
    const registration = await navigator.serviceWorker.register("/service-worker.js");
    console.log("✅ Service Worker registered:", registration);

    // 2️⃣ Fetch the VAPID Public Key from backend
    const res = await fetch("http://127.0.0.1:8000/reminders/vapid-public-key");
    const { vapidPublicKey } = await res.json();
    const convertedKey = urlBase64ToUint8Array(vapidPublicKey);

    // 3️⃣ Check if already subscribed (avoid duplicates)
    let subscription = await registration.pushManager.getSubscription();
    if (!subscription) {
      subscription = await registration.pushManager.subscribe({
        userVisibleOnly: true,
        applicationServerKey: convertedKey,
      });
      console.log("🆕 New push subscription created.");
    } else {
      console.log("📬 Already subscribed to push notifications.");
    }

    // 4️⃣ Get logged-in user ID
    const user = JSON.parse(localStorage.getItem("user"));
    if (!user || !user.id) {
      console.warn("⚠️ No logged-in user found — skipping push subscription");
      return;
    }

    // 5️⃣ Send both user_id and subscription to backend
    await fetch("http://127.0.0.1:8000/reminders/subscribe", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        user_id: user.id,
        subscription: subscription.toJSON(),
      }),
    });

    console.log("📨 Push subscription registered for user:", user.id);
  } catch (err) {
    console.error("Push setup failed:", err);
  }
}

// Helper: Base64 → Uint8Array
function urlBase64ToUint8Array(base64String) {
  const padding = "=".repeat((4 - (base64String.length % 4)) % 4);
  const base64 = (base64String + padding).replace(/-/g, "+").replace(/_/g, "/");
  const rawData = window.atob(base64);
  const outputArray = new Uint8Array(rawData.length);
  for (let i = 0; i < rawData.length; ++i) outputArray[i] = rawData.charCodeAt(i);
  return outputArray;
}

// 🔔 Call automatically for now
registerServiceWorkerAndSubscribe();
