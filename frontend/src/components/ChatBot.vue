<template>
  <div :class="['chatbot-page', { dark: effectiveDarkMode }]">
    <!-- Cosmic Background -->
    <div class="cosmic-background">
      <div class="star star-1"></div>
      <div class="star star-2"></div>
      <div class="star star-3"></div>
      <div class="glow-orb orb-1"></div>
    </div>

    <!-- Privacy Overlay -->
    <div class="privacy-overlay" v-if="isBlurred">
      <div class="privacy-card">
        <svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <rect x="3" y="11" width="18" height="11" rx="2" ry="2"></rect>
          <path d="M7 11V7a5 5 0 0 1 10 0v4"></path>
        </svg>
        <h3>Privacy Mode Active</h3>
        <p>Your chat is protected</p>
        <button @click="unblurred = true" class="unlock-btn">
          <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <rect x="3" y="11" width="18" height="11" rx="2" ry="2"></rect>
            <path d="M7 11V7a5 5 0 0 1 9.9-1"></path>
          </svg>
          Unlock & View
        </button>
      </div>
    </div>

    <div class="container">
      <!-- Page Header -->
      <div class="page-header">
        <div class="header-content">
          <div class="header-icon">
            <svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M12 8V4H8"></path>
              <rect width="16" height="12" x="4" y="8" rx="2"></rect>
              <path d="M2 14h2"></path>
              <path d="M20 14h2"></path>
              <path d="M15 13v2"></path>
              <path d="M9 13v2"></path>
            </svg>
          </div>
          <div>
            <h1>AI Assistant</h1>
            <p>Your personal productivity companion</p>
          </div>
        </div>
      </div>

      <!-- Chat Container -->
      <div :class="['chat-container', { blurred: isBlurred }]">
        <div class="chat-layout">
          <!-- Robot Mascot -->
          <div class="robot-section">
            <div class="robot-container">
  <div ref="lottieContainer" class="lottie-robot"></div>

  <div class="robot-info">
    <h3>DayPilot Assistant</h3>
    <div class="status-indicator">
      <span class="status-dot"></span>
      <span>Online & Ready</span>
    </div>
  </div>
</div>


            <!-- Quick Actions -->
            <div class="quick-actions">
              <h4>Quick Actions</h4>
              <button @click="sendQuickMessage('Show my schedule for today')" class="quick-btn">
                <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect>
                  <line x1="16" y1="2" x2="16" y2="6"></line>
                  <line x1="8" y1="2" x2="8" y2="6"></line>
                  <line x1="3" y1="10" x2="21" y2="10"></line>
                </svg>
                Today's Schedule
              </button>
              <button @click="sendQuickMessage('What are my habits?')" class="quick-btn">
                <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline>
                </svg>
                My Habits
              </button>
              <button @click="sendQuickMessage('Give me productivity tips')" class="quick-btn">
                <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <circle cx="12" cy="12" r="10"></circle>
                  <path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"></path>
                  <line x1="12" y1="17" x2="12.01" y2="17"></line>
                </svg>
                Tips & Advice
              </button>
              <button @click="clearChat" class="quick-btn clear-btn">
                <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <polyline points="3 6 5 6 21 6"></polyline>
                  <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
                </svg>
                Clear Chat
              </button>
            </div>
          </div>

          <!-- Chat Window -->
          <div class="chat-section">
            <div class="chat-card">
              <div class="chat-header">
                <div class="chat-header-info">
                  <div class="avatar">
                    <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                      <path d="M12 8V4H8"></path>
                      <rect width="16" height="12" x="4" y="8" rx="2"></rect>
                      <path d="M2 14h2"></path>
                      <path d="M20 14h2"></path>
                      <path d="M15 13v2"></path>
                      <path d="M9 13v2"></path>
                    </svg>
                  </div>
                  <div>
                    <h4>DayPilot AI</h4>
                    <span class="online-status">Active now</span>
                  </div>
                </div>
              </div>

              <div class="chat-messages" ref="chatWindow">
                <div
                  v-for="(msg, index) in messages"
                  :key="index"
                  :class="['message-wrapper', msg.sender]"
                >
                  <div class="message-bubble">
                    <p class="message-text">{{ msg.text }}</p>
                    <span class="message-time">{{ msg.time }}</span>
                  </div>
                </div>

                <!-- Typing Indicator -->
                <div v-if="isTyping" class="message-wrapper bot">
                  <div class="message-bubble typing-bubble">
                    <div class="typing-indicator">
                      <span></span>
                      <span></span>
                      <span></span>
                    </div>
                  </div>
                </div>
              </div>

              <div class="chat-input-area">
                <div class="input-container">
                  <input
                    v-model="userInput"
                    placeholder="Type your message..."
                    @keyup.enter="sendMessage"
                    class="chat-input"
                  />
                  <button @click="sendMessage" class="send-btn" :disabled="!userInput.trim()">
                    <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                      <line x1="22" y1="2" x2="11" y2="13"></line>
                      <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
                    </svg>
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import API from "@/api/api";
import lottie from "lottie-web";
import robotAnimation from "@/assets/robot-chat.json";

export default {
  props: ['isDarkMode'],
  data() {
    return {
      userInput: "",
      messages: [],
      sessionId: localStorage.getItem("chatSessionId") || null,
      unblurred: false,
      localDarkMode: JSON.parse(localStorage.getItem("darkMode")) || false,
      isTyping: false,
      userName: localStorage.getItem("fullName") || "User",
    };
  },

  computed: {
    effectiveDarkMode() {
      return this.isDarkMode !== undefined ? this.isDarkMode : this.localDarkMode;
    },

    isBlurred() {
      return JSON.parse(localStorage.getItem("privacyMode")) && !this.unblurred;
    }
  },

  watch: {
    isDarkMode(newVal) {
      this.localDarkMode = newVal;
    },

    messages: {
      handler(newMessages) {
        localStorage.setItem("chatMessages", JSON.stringify(newMessages));
        this.scrollToBottom();
      },
      deep: true,
    },

    sessionId(newId) {
      localStorage.setItem("chatSessionId", newId);
    },
  },

  methods: {
    initializeChat() {
      const storedMessages = JSON.parse(localStorage.getItem("chatMessages"));
      
      if (storedMessages && storedMessages.length > 0) {
        this.messages = storedMessages;
      } else {
        // Initial greeting
        const greeting = this.getGreeting();
        const welcomeMessage = {
          text: `${greeting} I'm DayPilot, your smart productivity assistant! 🤖`,
          sender: "bot",
          time: this.getCurrentTime()
        };
        
        const introMessage = {
          text: `I can help you manage your schedule, track habits, and boost your productivity. What would you like to know?`,
          sender: "bot",
          time: this.getCurrentTime()
        };

        this.messages.push(welcomeMessage);
        
        setTimeout(() => {
          this.messages.push(introMessage);
        }, 1000);
      }
    },

    getGreeting() {
      const hour = new Date().getHours();
      const firstName = this.userName.split(' ')[0];
      
      if (hour < 12) {
        return `Good morning, ${firstName}! ☀️`;
      } else if (hour < 18) {
        return `Good afternoon, ${firstName}! 🌤️`;
      } else {
        return `Good evening, ${firstName}! 🌙`;
      }
    },

    getCurrentTime() {
      const now = new Date();
      return now.toLocaleTimeString('en-US', {
        hour: '2-digit',
        minute: '2-digit',
        hour12: true
      });
    },

    async sendMessage() {
      if (!this.userInput.trim()) return;

      const userMessage = {
        text: this.userInput,
        sender: "user",
        time: this.getCurrentTime()
      };

      this.messages.push(userMessage);
      const query = this.userInput;
      this.userInput = "";
      
      this.isTyping = true;

      try {
        const res = await API.post("/chatbot/", {
          message: query,
          session_id: this.sessionId,
        });

        // Simulate thinking delay
        await new Promise(resolve => setTimeout(resolve, 800));

        this.isTyping = false;

        const botMessage = {
          text: res.data.reply,
          sender: "bot",
          time: this.getCurrentTime()
        };

        this.messages.push(botMessage);
        
        if (res.data.session_id) {
          this.sessionId = res.data.session_id;
        }
      } catch (error) {
        this.isTyping = false;
        this.messages.push({
          text: "⚠️ Sorry, I couldn't process that right now. Please try again.",
          sender: "bot",
          time: this.getCurrentTime()
        });
      }
    },

     
    sendQuickMessage(message) {
      this.userInput = message;
      this.sendMessage();
    },

    initLottie() {
  if (this.$refs.lottieContainer) {
    this.robotAnimInstance = lottie.loadAnimation({
      container: this.$refs.lottieContainer,
      renderer: "svg",
      loop: true,
      autoplay: true,
      animationData: robotAnimation,
    });
  }
},

    clearChat() {
      if (confirm("Clear all chat history?")) {
        this.messages = [];
        localStorage.removeItem("chatMessages");
        localStorage.removeItem("chatSessionId");
        this.sessionId = null;
        this.initializeChat();
      }
    },

    scrollToBottom() {
      this.$nextTick(() => {
        const container = this.$refs.chatWindow;
        if (container) {
          container.scrollTop = container.scrollHeight;
        }
      });
    },

    handleStorageChange(e) {
      if (e.key === 'darkMode') {
        this.localDarkMode = JSON.parse(e.newValue);
      }
    },

    handleDarkModeChange(e) {
      this.localDarkMode = e.detail;
    },
  },

  mounted() {
    this.initializeChat();
    this.scrollToBottom();
    this.initLottie();
    window.addEventListener('storage', this.handleStorageChange);
    window.addEventListener('darkModeChanged', this.handleDarkModeChange);
    
    const storedDarkMode = localStorage.getItem("darkMode");
    if (storedDarkMode !== null) {
      this.localDarkMode = JSON.parse(storedDarkMode);
    }
  },

  beforeUnmount() {
    window.removeEventListener('storage', this.handleStorageChange);
    window.removeEventListener('darkModeChanged', this.handleDarkModeChange);
    if (this.robotAnimInstance) this.robotAnimInstance.destroy();

  },
};
</script>

<style scoped>
.lottie-robot {
  width: 180px;
  height: 180px;
  margin: 0 auto 24px;
  animation: float-robot 3s ease-in-out infinite;
}

@keyframes float-robot {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-10px); }
}

.chatbot-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #f8fafc 0%, #e8f1f8 100%);
  padding: 32px 24px;
  position: relative;
  overflow: hidden;
}

.dark {
  background: linear-gradient(135deg, #0a0e1a 0%, #161d2f 100%);
}

/* Cosmic Background */
.cosmic-background {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  pointer-events: none;
  z-index: 0;
}

.star {
  position: absolute;
  width: 2px;
  height: 2px;
  background: #60a5fa;
  border-radius: 50%;
  animation: twinkle 3s ease-in-out infinite;
  box-shadow: 0 0 4px #60a5fa;
}

.star-1 { top: 15%; left: 20%; animation-delay: 0s; }
.star-2 { top: 40%; right: 30%; animation-delay: 1s; }
.star-3 { bottom: 30%; left: 40%; animation-delay: 2s; }

@keyframes twinkle {
  0%, 100% { opacity: 0.3; transform: scale(1); }
  50% { opacity: 1; transform: scale(1.5); }
}

.glow-orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  opacity: 0.15;
  animation: float-orb 20s ease-in-out infinite;
}

.orb-1 {
  width: 400px;
  height: 400px;
  background: linear-gradient(135deg, #3b82f6, #8b5cf6);
  top: -100px;
  right: -100px;
}

.dark .orb-1 {
  background: linear-gradient(135deg, #1e40af, #6366f1);
  opacity: 0.2;
}

@keyframes float-orb {
  0%, 100% { transform: translate(0, 0) scale(1); }
  50% { transform: translate(30px, -30px) scale(1.1); }
}

/* Container */
.container {
  max-width: 1400px;
  margin: 0 auto;
  position: relative;
  z-index: 1;
}

/* Page Header */
.page-header {
  margin-bottom: 32px;
  animation: slideDown 0.6s ease;
}

@keyframes slideDown {
  from {
    opacity: 0;
    transform: translateY(-20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.header-content {
  display: flex;
  align-items: center;
  gap: 16px;
}

.header-icon {
  width: 60px;
  height: 60px;
  border-radius: 16px;
  background: rgba(59, 130, 246, 0.1);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(59, 130, 246, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #3b82f6;
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.15);
}

.dark .header-icon {
  background: rgba(59, 130, 246, 0.15);
  border-color: rgba(59, 130, 246, 0.3);
  color: #60a5fa;
}

.page-header h1 {
  font-size: 2rem;
  font-weight: 700;
  margin: 0;
  background: linear-gradient(135deg, #1a202c 0%, #3b82f6 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.dark .page-header h1 {
  background: linear-gradient(135deg, #e4e6eb 0%, #60a5fa 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.page-header p {
  color: #6b7280;
  margin: 4px 0 0 0;
  font-size: 0.9375rem;
}

.dark .page-header p {
  color: #9ca3af;
}

/* Privacy Overlay */
.privacy-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.7);
  backdrop-filter: blur(10px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

.privacy-card {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  border-radius: 24px;
  padding: 40px;
  text-align: center;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  animation: scaleIn 0.4s ease;
  max-width: 400px;
}

.dark .privacy-card {
  background: rgba(26, 31, 46, 0.95);
}

@keyframes scaleIn {
  from {
    opacity: 0;
    transform: scale(0.9);
  }
  to {
    opacity: 1;
    transform: scale(1);
  }
}

.privacy-card svg {
  color: #3b82f6;
  margin-bottom: 20px;
}

.dark .privacy-card svg {
  color: #60a5fa;
}

.privacy-card h3 {
  font-size: 1.5rem;
  font-weight: 700;
  margin: 0 0 8px 0;
  color: #1a202c;
}

.dark .privacy-card h3 {
  color: #e4e6eb;
}

.privacy-card p {
  color: #6b7280;
  margin: 0 0 24px 0;
}

.dark .privacy-card p {
  color: #9ca3af;
}

.unlock-btn {
  background: linear-gradient(135deg, #3b82f6, #8b5cf6);
  color: white;
  border: none;
  padding: 12px 32px;
  border-radius: 12px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  display: inline-flex;
  align-items: center;
  gap: 8px;
}

.unlock-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(59, 130, 246, 0.4);
}

.blurred {
  filter: blur(12px);
  pointer-events: none;
  user-select: none;
}

/* Chat Container */
.chat-container {
  animation: fadeInUp 0.8s ease;
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.chat-layout {
  display: grid;
  grid-template-columns: 320px 1fr;
  gap: 24px;
}

/* Robot Section */
.robot-section {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.robot-container {
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(20px);
  border-radius: 24px;
  border: 1px solid rgba(59, 130, 246, 0.2);
  padding: 32px;
  text-align: center;
  box-shadow: 0 8px 32px rgba(59, 130, 246, 0.12);
}

.dark .robot-container {
  background: rgba(26, 31, 46, 0.9);
  border-color: rgba(59, 130, 246, 0.3);
}

/* Robot Mascot */
.robot-mascot {
  width: 150px;
  height: 180px;
  margin: 0 auto 24px;
  position: relative;
  animation: float-robot 3s ease-in-out infinite;
}

@keyframes float-robot {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-10px); }
}

.robot-head {
  width: 100px;
  height: 100px;
  background: linear-gradient(135deg, #60a5fa, #3b82f6);
  border-radius: 50%;
  margin: 0 auto;
  position: relative;
  box-shadow: 0 8px 24px rgba(59, 130, 246, 0.3);
}

.antenna {
  position: absolute;
  top: -20px;
  left: 50%;
  transform: translateX(-50%);
  width: 4px;
  height: 20px;
  background: #3b82f6;
}

.antenna-ball {
  position: absolute;
  top: -8px;
  left: 50%;
  transform: translateX(-50%);
  width: 12px;
  height: 12px;
  background: #fbbf24;
  border-radius: 50%;
  animation: pulse 2s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% { transform: translateX(-50%) scale(1); }
  50% { transform: translateX(-50%) scale(1.2); }
}

.robot-face {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
}

.robot-eyes {
  display: flex;
  gap: 20px;
  margin-bottom: 10px;
}

.eye {
  width: 16px;
  height: 16px;
  background: white;
  border-radius: 50%;
  position: relative;
}

.eye::after {
  content: '';
  position: absolute;
  width: 8px;
  height: 8px;
  background: #1a202c;
  border-radius: 50%;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
}

.talking .eye {
  animation: blink 3s infinite;
}

@keyframes blink {
  0%, 90%, 100% { transform: scaleY(1); }
  95% { transform: scaleY(0.1); }
}

.robot-mouth {
  width: 40px;
  height: 20px;
  border: 3px solid white;
  border-top: none;
  border-radius: 0 0 20px 20px;
}

.talking .robot-mouth {
  animation: talk 0.5s infinite;
}

@keyframes talk {
  0%, 100% { height: 20px; }
  50% { height: 15px; }
}

.robot-body {
  width: 80px;
  height: 60px;
  background: linear-gradient(135deg, #e0f2fe, #bfdbfe);
  border-radius: 16px;
  margin: 0 auto;
  position: relative;
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.2);
}

.body-light {
  width: 12px;
  height: 12px;
  background: #10b981;
  border-radius: 50%;
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  animation: glow 2s ease-in-out infinite;
}

@keyframes glow {
  0%, 100% { opacity: 1; box-shadow: 0 0 10px #10b981; }
  50% { opacity: 0.5; box-shadow: 0 0 5px #10b981; }
}

.robot-arms {
  position: absolute;
  width: 100%;
  top: 120px;
}

.arm {
  position: absolute;
  width: 30px;
  height: 8px;
  background: #60a5fa;
  border-radius: 4px;
}

.left-arm {
  left: 20px;
  transform: rotate(-30deg);
  transform-origin: right center;
  animation: wave-left 2s ease-in-out infinite;
}

.right-arm {
  right: 20px;
  transform: rotate(30deg);
  transform-origin: left center;
  animation: wave-right 2s ease-in-out infinite;
}

@keyframes wave-left {
  0%, 100% { transform: rotate(-30deg); }
  50% { transform: rotate(-45deg); }
}

@keyframes wave-right {
  0%, 100% { transform: rotate(30deg); }
  50% { transform: rotate(45deg); }
}

.robot-info h3 {
  font-size: 1.125rem;
  font-weight: 600;
  margin: 0 0 8px 0;
  color: #1a202c;
}

.dark .robot-info h3 {
  color: #e4e6eb;
}

.status-indicator {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  font-size: 0.875rem;
  color: #6b7280;
}

.dark .status-indicator {
  color: #9ca3af;
}

.status-dot {
  width: 8px;
  height: 8px;
  background: #10b981;
  border-radius: 50%;
  animation: pulse-dot 2s ease-in-out infinite;
}

@keyframes pulse-dot {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

/* Quick Actions */
.quick-actions {
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(20px);
  border-radius: 20px;
  border: 1px solid rgba(59, 130, 246, 0.2);
  padding: 20px;
  box-shadow: 0 4px 20px rgba(59, 130, 246, 0.08);
}

.dark .quick-actions {
  background: rgba(26, 31, 46, 0.9);
  border-color: rgba(59, 130, 246, 0.3);
}

.quick-actions h4 {
  font-size: 0.875rem;
  font-weight: 600;
  color: #6b7280;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  margin: 0 0 12px 0;
}

.dark .quick-actions h4 {
  color: #9ca3af;
}

.quick-btn {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 16px;
  background: rgba(59, 130, 246, 0.05);
  border: 1px solid rgba(59, 130, 246, 0.2);
  border-radius: 12px;
  color: #3b82f6;
  font-weight: 500;
  font-size: 0.875rem;
  cursor: pointer;
  transition: all 0.3s ease;
  margin-bottom: 8px;
  text-align: left;
}

.quick-btn:last-child {
  margin-bottom: 0;
}

.quick-btn:hover {
  background: rgba(59, 130, 246, 0.1);
  border-color: rgba(59, 130, 246, 0.3);
  transform: translateX(4px);
}

.dark .quick-btn {
  background: rgba(59, 130, 246, 0.1);
  border-color: rgba(59, 130, 246, 0.3);
  color: #60a5fa;
}

.dark .quick-btn:hover {
  background: rgba(59, 130, 246, 0.15);
}

.clear-btn {
  background: rgba(239, 68, 68, 0.05);
  border-color: rgba(239, 68, 68, 0.2);
  color: #dc2626;
  margin-top: 12px;
}

.clear-btn:hover {
  background: rgba(239, 68, 68, 0.1);
  border-color: rgba(239, 68, 68, 0.3);
}

.dark .clear-btn {
  background: rgba(239, 68, 68, 0.1);
  border-color: rgba(239, 68, 68, 0.3);
  color: #f87171;
}

/* Chat Section */
.chat-section {
  display: flex;
  flex-direction: column;
}

.chat-card {
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(20px);
  border-radius: 24px;
  border: 1px solid rgba(59, 130, 246, 0.2);
  box-shadow: 0 8px 32px rgba(59, 130, 246, 0.12);
  overflow: hidden;
  display: flex;
  flex-direction: column;
  height: 700px;
}

.dark .chat-card {
  background: rgba(26, 31, 46, 0.9);
  border-color: rgba(59, 130, 246, 0.3);
}

.chat-header {
  padding: 20px 24px;
  border-bottom: 1px solid rgba(59, 130, 246, 0.1);
  background: rgba(59, 130, 246, 0.03);
}

.dark .chat-header {
  border-color: rgba(59, 130, 246, 0.2);
  background: rgba(59, 130, 246, 0.05);
}

.chat-header-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.avatar {
  width: 40px;
  height: 40px;
  border-radius: 12px;
  background: linear-gradient(135deg, #3b82f6, #8b5cf6);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.chat-header-info h4 {
  font-size: 1rem;
  font-weight: 600;
  margin: 0 0 2px 0;
  color: #1a202c;
}

.dark .chat-header-info h4 {
  color: #e4e6eb;
}

.online-status {
  font-size: 0.75rem;
  color: #10b981;
  display: flex;
  align-items: center;
  gap: 4px;
}

.online-status::before {
  content: '';
  width: 6px;
  height: 6px;
  background: #10b981;
  border-radius: 50%;
  display: inline-block;
}

/* Chat Messages */
.chat-messages {
  flex: 1;
  padding: 24px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.chat-messages::-webkit-scrollbar {
  width: 6px;
}

.chat-messages::-webkit-scrollbar-track {
  background: transparent;
}

.chat-messages::-webkit-scrollbar-thumb {
  background: rgba(59, 130, 246, 0.3);
  border-radius: 3px;
}

.chat-messages::-webkit-scrollbar-thumb:hover {
  background: rgba(59, 130, 246, 0.5);
}

.message-wrapper {
  display: flex;
  gap: 8px;
  animation: slideInMessage 0.3s ease;
}

@keyframes slideInMessage {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.message-wrapper.user {
  justify-content: flex-end;
}

.message-bubble {
  max-width: 70%;
  padding: 12px 16px;
  border-radius: 16px;
  position: relative;
}

.message-wrapper.bot .message-bubble {
  background: rgba(59, 130, 246, 0.1);
  border: 1px solid rgba(59, 130, 246, 0.2);
  border-radius: 16px 16px 16px 4px;
}

.dark .message-wrapper.bot .message-bubble {
  background: rgba(59, 130, 246, 0.15);
  border-color: rgba(59, 130, 246, 0.3);
}

.message-wrapper.user .message-bubble {
  background: linear-gradient(135deg, #3b82f6, #8b5cf6);
  color: white;
  border-radius: 16px 16px 4px 16px;
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3);
}

.message-text {
  margin: 0 0 6px 0;
  font-size: 0.9375rem;
  line-height: 1.5;
  color: #1a202c;
}

.dark .message-text {
  color: #e4e6eb;
}

.message-wrapper.user .message-text {
  color: white;
}

.message-time {
  font-size: 0.6875rem;
  opacity: 0.7;
  color: #6b7280;
}

.dark .message-time {
  color: #9ca3af;
}

.message-wrapper.user .message-time {
  color: rgba(255, 255, 255, 0.8);
}

/* Typing Indicator */
.typing-bubble {
  background: rgba(59, 130, 246, 0.1);
  border: 1px solid rgba(59, 130, 246, 0.2);
  padding: 16px 20px;
}

.dark .typing-bubble {
  background: rgba(59, 130, 246, 0.15);
  border-color: rgba(59, 130, 246, 0.3);
}

.typing-indicator {
  display: flex;
  gap: 4px;
  align-items: center;
}

.typing-indicator span {
  width: 8px;
  height: 8px;
  background: #3b82f6;
  border-radius: 50%;
  animation: typing 1.4s infinite;
}

.dark .typing-indicator span {
  background: #60a5fa;
}

.typing-indicator span:nth-child(1) {
  animation-delay: 0s;
}

.typing-indicator span:nth-child(2) {
  animation-delay: 0.2s;
}

.typing-indicator span:nth-child(3) {
  animation-delay: 0.4s;
}

@keyframes typing {
  0%, 60%, 100% {
    transform: translateY(0);
    opacity: 0.7;
  }
  30% {
    transform: translateY(-10px);
    opacity: 1;
  }
}

/* Chat Input */
.chat-input-area {
  padding: 20px 24px;
  border-top: 1px solid rgba(59, 130, 246, 0.1);
  background: rgba(59, 130, 246, 0.03);
}

.dark .chat-input-area {
  border-color: rgba(59, 130, 246, 0.2);
  background: rgba(59, 130, 246, 0.05);
}

.input-container {
  display: flex;
  gap: 12px;
  align-items: center;
}

.chat-input {
  flex: 1;
  padding: 12px 20px;
  border: 1px solid rgba(59, 130, 246, 0.2);
  border-radius: 12px;
  font-size: 0.9375rem;
  background: rgba(255, 255, 255, 0.8);
  color: #1a202c;
  transition: all 0.3s ease;
}

.chat-input:focus {
  outline: none;
  border-color: #3b82f6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

.dark .chat-input {
  background: rgba(26, 31, 46, 0.8);
  border-color: rgba(59, 130, 246, 0.3);
  color: #e4e6eb;
}

.send-btn {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  background: linear-gradient(135deg, #3b82f6, #8b5cf6);
  border: none;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s ease;
  flex-shrink: 0;
}

.send-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(59, 130, 246, 0.4);
}

.send-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* Responsive */
@media (max-width: 1024px) {
  .chat-layout {
    grid-template-columns: 1fr;
  }

  .robot-section {
    order: 2;
  }

  .chat-section {
    order: 1;
  }

  .robot-container {
    display: flex;
    align-items: center;
    gap: 24px;
    text-align: left;
  }

  .robot-mascot {
    width: 120px;
    height: 140px;
    margin: 0;
  }

  .robot-head {
    width: 80px;
    height: 80px;
  }

  .robot-body {
    width: 60px;
    height: 45px;
  }

  .quick-actions {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 12px;
  }

  .quick-actions h4 {
    grid-column: 1 / -1;
  }

  .clear-btn {
    grid-column: 1 / -1;
  }
}

@media (max-width: 768px) {
  .chatbot-page {
    padding: 20px 16px;
  }

  .page-header h1 {
    font-size: 1.5rem;
  }

  .header-icon {
    width: 50px;
    height: 50px;
  }

  .chat-card {
    height: 600px;
  }

  .message-bubble {
    max-width: 85%;
  }

  .robot-container {
    flex-direction: column;
    text-align: center;
  }

  .quick-actions {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 480px) {
  .chat-card {
    height: 500px;
  }

  .chat-messages {
    padding: 16px;
  }

  .chat-input-area {
    padding: 16px;
  }

  .message-bubble {
    max-width: 90%;
  }

  .robot-mascot {
    width: 100px;
    height: 120px;
  }
}
</style>