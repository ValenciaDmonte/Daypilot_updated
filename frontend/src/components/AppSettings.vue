<template>
  <div class="settings-container">
    <h2>⚙️ Notification Settings</h2>

    <div class="setting-item">
      <label>📚 Timetable Notifications</label>
      <input type="checkbox" v-model="settings.timetable_notifications" @change="updateSettings" />
    </div>

    <div class="setting-item">
      <label>💪 Habit Notifications</label>
      <input type="checkbox" v-model="settings.habit_notifications" @change="updateSettings" />
    </div>

    <div class="setting-item">
      <label>📧 Daily Email Report</label>
      <input type="checkbox" v-model="settings.daily_email_report" @change="updateSettings" />
    </div>

    <hr />

    <div class="setting-item">
      <label>🕒 Daily Email Time</label>
      <input type="time" v-model="settings.daily_email_time" @change="updateSettings" />
    </div>

    <div class="setting-item">
      <label>⏰ Habit Reminder Time</label>
      <input type="time" v-model="settings.habit_reminder_time" @change="updateSettings" />
    </div>

    <p class="status">{{ statusMessage }}</p>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import axios from "axios";

const userId = 1; // (replace with actual logged-in user ID)
const settings = ref({
  timetable_notifications: true,
  habit_notifications: true,
  daily_email_report: true,
  daily_email_time: "21:30",
  habit_reminder_time: "08:00"
});

const statusMessage = ref("");

async function fetchSettings() {
  try {
    const res = await axios.get(`http://127.0.0.1:8000/settings/${userId}`);
    settings.value = res.data;
  } catch (err) {
    console.error("❌ Failed to fetch settings:", err);
  }
}

async function updateSettings() {
  try {
    await axios.put(`http://127.0.0.1:8000/settings/${userId}`, settings.value);
    statusMessage.value = "✅ Settings updated!";
    setTimeout(() => (statusMessage.value = ""), 2000);
  } catch (err) {
    console.error("❌ Failed to update settings:", err);
    statusMessage.value = "⚠️ Update failed!";
  }
}

onMounted(fetchSettings);
</script>

<style scoped>
.settings-container {
  max-width: 500px;
  margin: 30px auto;
  padding: 20px;
  border-radius: 12px;
  background: #f9f9ff;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.05);
  font-family: "Inter", sans-serif;
}
h2 {
  text-align: center;
  margin-bottom: 25px;
  color: #0077cc;
}
.setting-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin: 15px 0;
  font-size: 1rem;
}
input[type="checkbox"] {
  width: 18px;
  height: 18px;
}
input[type="time"] {
  padding: 6px 10px;
  border-radius: 5px;
  border: 1px solid #ccc;
}
.status {
  text-align: center;
  margin-top: 20px;
  color: #0077cc;
  font-weight: 500;
}
hr {
  margin: 25px 0;
  border: 0.5px solid #ddd;
}
</style>
