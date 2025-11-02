// public/service-worker.js

self.addEventListener("push", function (event) {
  if (!event.data) return;

  const data = event.data.json();
  console.log("Push received:", data);

  const options = {
    body: data.body,
    icon: "/favicon.ico",
    badge: "/favicon.ico",
    vibrate: [200, 100, 200],
    actions: [
      { action: "open", title: "Open App" },
      { action: "dismiss", title: "Dismiss" },
    ],
  };

  // ✅ This line is what actually shows the popup
  event.waitUntil(
    self.registration.showNotification(data.title || "Reminder", options)
  );
});

self.addEventListener("notificationclick", function (event) {
  event.notification.close();
  if (event.action === "open") {
    event.waitUntil(clients.openWindow("/"));
  }
});
