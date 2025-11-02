<template>
  <div class="login-page">
    <!-- Starfield background -->
    <canvas id="starfield"></canvas>

    <!-- Flex container for robot + login -->
    <div class="login-content">
      <!-- Dancing Robot Animation -->
      <div class="robot-container" ref="animationContainer"></div>

      <!-- Login Form -->
      <div class="login-container d-flex flex-column justify-content-center align-items-center">
        <h2 class="login-title">Login</h2>
        <form class="login-form" @submit.prevent="login">
          <input
            v-model="email"
            type="email"
            placeholder="Email ID"
            class="form-input"
            required
          />
          <input
            v-model="password"
            type="password"
            placeholder="Password"
            class="form-input"
            required
          />
          <button type="submit" class="btn btn-primary login-btn">Login</button>
        </form>
        <p class="login-message">{{ message }}</p>
      </div>
    </div>
  </div>
   <AppFooter />
</template>

<script>
import API from '../api/api';
import lottie from 'lottie-web';
import robotDance from '@/assets/robot_dance.json';
import AppFooter from './AppFooter.vue';

export default {
  components: { AppFooter },
  name: 'LoginPage',
  data() {
    return {
      email: '',
      password: '',
      message: ''
    };
  },
  mounted() {
    // 🕺 Robot animation
    lottie.loadAnimation({
      container: this.$refs.animationContainer,
      renderer: 'svg',
      loop: true,
      autoplay: true,
      animationData: robotDance,
    });

    // ✨ Starfield background
    const canvas = document.getElementById('starfield');
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;
    const ctx = canvas.getContext('2d');

    const stars = [];
    for (let i = 0; i < 200; i++) {
      stars.push({
        x: Math.random() * canvas.width,
        y: Math.random() * canvas.height,
        radius: Math.random() * 1.5,
        speed: Math.random() * 0.5 + 0.2,
      });
    }

    function animate() {
      ctx.fillStyle = 'rgba(0,0,0,0.1)';
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      ctx.fillStyle = '#fff';
      stars.forEach(star => {
        ctx.beginPath();
        ctx.arc(star.x, star.y, star.radius, 0, Math.PI * 2);
        ctx.fill();
        star.y += star.speed;
        if (star.y > canvas.height) star.y = 0;
      });
      requestAnimationFrame(animate);
    }
    animate();
  },
  methods: {
    async login() {
      try {
        const res = await API.post('/users/login', {
          email: this.email,
          password: this.password
        });

        if (res.data.access_token) {
  localStorage.setItem("token", res.data.access_token);
  localStorage.setItem("user", JSON.stringify(res.data)); // ✅ store whole user
  this.message = "Login successful!";
  this.$router.push("/dashboard");
} else {
          this.message = "Login failed!";
        }
      } catch (err) {
        if (err.response && err.response.status === 400) {
          this.message = "Invalid credentials";
        } else {
          this.message = "User not found or server error";
        }
      }
    }
  }
};
</script>


<style scoped>

.login-page {
  position: relative;
  height: 100vh;
  width: 100vw;
  overflow: hidden;
  display: flex;
  justify-content: center;
  align-items: center;
}

#starfield {
  position: fixed;
  top: 0;
  left: 0;
  z-index: -1;
}

/* Flex container for robot + login */
.login-content {
  display: flex;
  align-items: center;
  gap: 50px; /* space between robot and form */
  z-index: 1;
}

/* Robot on the left */
.robot-container {
  width: 300px;
  flex-shrink: 0;
}

/* Login form on the right */
.login-container {
  min-width: 350px;
  padding: 2rem;
  background: rgba(0, 0, 0, 0.6);
  border-radius: 15px;
  text-align: center;
  color: white;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
}

/* Existing login form styles */
.login-title {
  font-size: 2.5rem;
  font-weight: 700;
  margin-bottom: 2rem;
}

.login-form {
  display: flex;
  flex-direction: column;
  gap: 1.2rem;
  width: 100%;
  max-width: 400px;
}

.form-input {
  padding: 0.75rem 1rem;
  font-size: 1.1rem;
  border-radius: 0.5rem;
  border: 1.5px solid #ccc;
  transition: border 0.3s ease, box-shadow 0.3s ease;
}

.form-input:focus {
  outline: none;
  border-color: #1976d2;
  box-shadow: 0 0 5px rgba(25, 118, 210, 0.5);
}

.login-btn {
  padding: 0.75rem 2rem;
  font-size: 1.2rem;
  border-radius: 0.5rem;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.login-btn:hover {
  transform: scale(1.05);
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.15);
}

.login-message {
  margin-top: 1rem;
  font-size: 1rem;
  color: #d32f2f;
}

/* Responsive for small screens */
@media (max-width: 768px) {
  .login-content {
    flex-direction: column; /* stack vertically */
    gap: 30px;
  }
  .robot-container {
    width: 200px;
  }
  .login-container {
    min-width: 300px;
    padding: 1.5rem;
  }
}

@media (max-width: 576px) {
  .login-title {
    font-size: 2rem;
  }
  .form-input {
    font-size: 1rem;
  }
  .login-btn {
    font-size: 1rem;
  }
}
</style>