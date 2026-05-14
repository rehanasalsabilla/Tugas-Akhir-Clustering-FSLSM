<template>
  <div class="auth-container">
    <div class="auth-card">
      
      <div class="auth-header">
        <h2>Selamat Datang Kembali! 👋</h2>
        <p>Masuk untuk melanjutkan belajarmu.</p>
      </div>

      <form @submit.prevent="handleLogin" class="auth-form">
        
        <div class="form-group">
          <label>Email</label>
          <input type="email" v-model="email" placeholder="nama@email.com" required />
        </div>

        <div class="form-group">
          <label>Password</label>
          <input type="password" v-model="password" placeholder="******" required />
        </div>

        <button type="submit" class="btn-submit">Masuk Sekarang</button>

      </form>

      <div class="demo-hint">
        <small>💡 <strong>Info Login Demo:</strong></small><br>
        <small>Siswa: <code>siswa@bimbel.com</code> / 123456</small><br>
        <small>Tutor: <code>tutor@bimbel.com</code> / 123456</small>
      </div>

      <div class="auth-footer">
        <p>Belum punya akun? <RouterLink to="/register">Daftar dulu</RouterLink></p>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import axios from 'axios'; // <-- Panggil kurirnya

const router = useRouter();
const email = ref('');
const password = ref('');

// --- FUNGSI LOGIN ASLI ---
const handleLogin = async () => {

  try {

    const response = await axios.post(
      `${import.meta.env.VITE_API_URL}/api/v1/auth/login/`,
      {
        email: email.value,
        password: password.value
      }
    );

    const userData = response.data;

    localStorage.setItem(
      'userToken',
      userData.token
    );

    localStorage.setItem(
      'userRole',
      userData.role
    );

    localStorage.setItem(
      'userName',
      userData.nama
    );

    window.dispatchEvent(
      new Event('auth-changed')
    );

    alert(
      `✅ Login Berhasil! Halo, ${userData.nama}`
    );

    // =========================
    // REDIRECT ROLE
    // =========================
    if (userData.role === 'admin') {

      router.push('/admin');

    }
    else if (userData.role === 'siswa') {

      router.push('/siswa');

    }
    else {

      router.push('/tutor');

    }

  }
  catch (error) {

    console.error(error);

    const pesan =
      error.response?.data?.error
      || "Email atau Password salah!";

    alert(
      "❌ Login Gagal: " + pesan
    );
  }
}
</script>

<style scoped>
/* Layout */
.auth-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 80vh;
  padding: 20px;
  background-color: var(--background);
}

/* Card */
.auth-card {
  background: var(--white);
  width: 100%;
  max-width: 400px;
  padding: 40px;
  border-radius: 16px;
  box-shadow: 0 10px 30px rgba(0,0,0,0.06);
  transition: 0.3s;
}

.auth-card:hover {
  transform: translateY(-3px);
}

/* Header */
.auth-header {
  text-align: center;
  margin-bottom: 30px;
}

.auth-header h2 {
  margin: 0 0 10px;
  color: var(--text-dark);
}

.auth-header p {
  color: #777;
  margin: 0;
}

/* Form */
.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-weight: 600;
  color: var(--text-dark);
}

.form-group input {
  width: 100%;
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 10px;
  box-sizing: border-box;
  transition: 0.2s;
}

/* Focus input */
.form-group input:focus {
  outline: none;
  border-color: var(--primary);
  box-shadow: 0 0 0 2px rgba(13, 33, 161, 0.1);
}

/* Button */
.btn-submit {
  width: 100%;
  padding: 14px;
  border: none;
  border-radius: 10px;
  color: white;
  font-weight: bold;
  cursor: pointer;
  background-color: var(--primary);
  transition: all 0.2s;
}

.btn-submit:hover {
  background-color: var(--primary-dark);
  transform: translateY(-2px);
}

/* Footer */
.auth-footer {
  margin-top: 20px;
  text-align: center;
  font-size: 0.9rem;
}

.auth-footer a {
  color: var(--primary);
  text-decoration: none;
  font-weight: bold;
}

.auth-footer a:hover {
  text-decoration: underline;
}

/* Demo Hint (pakai warna accent kuning) */
.demo-hint {
  background: #fff9e6;
  padding: 12px;
  border-radius: 10px;
  margin-top: 20px;
  font-size: 0.85rem;
  color: #8a6d1f;
  text-align: center;
  border: 1px solid #ffe08a;
}

/* ===================================================== */
/* =============== RESPONSIVE TAMBAHAN ================== */
/* ===================================================== */

/* ===== Tablet (<= 768px) ===== */
@media (max-width: 768px) {

  .auth-container {
    padding: 20px;
    align-items: flex-start;
  }

  .auth-card {
    max-width: 100%;
    padding: 30px 20px;
    border-radius: 12px;
  }

  .auth-header h2 {
    font-size: 1.5rem;
  }

  .auth-header p {
    font-size: 0.9rem;
  }

  .form-group input {
    padding: 10px;
    font-size: 0.95rem;
  }

  .btn-submit {
    padding: 12px;
    font-size: 0.95rem;
  }

  .demo-hint {
    font-size: 0.8rem;
  }
}


/* ===== Mobile (<= 480px) ===== */
@media (max-width: 480px) {

  .auth-container {
    padding: 10px;
  }

  .auth-card {
    padding: 25px 15px;
    border-radius: 10px;
    max-height: none; /* biar tidak kepotong */
  }

  .auth-header h2 {
    font-size: 1.3rem;
  }

  .auth-header p {
    font-size: 0.85rem;
  }

  .form-group {
    margin-bottom: 15px;
  }

  .form-group input {
    padding: 10px;
    font-size: 0.9rem;
  }

  .btn-submit {
    padding: 12px;
    font-size: 0.9rem;
  }

  .demo-hint {
    font-size: 0.75rem;
    padding: 10px;
  }

  .auth-footer {
    font-size: 0.8rem;
  }
}


/* ===== Mobile Kecil (<= 360px) ===== */
@media (max-width: 360px) {

  .auth-header h2 {
    font-size: 1.1rem;
  }

  .auth-header p {
    font-size: 0.75rem;
  }

  .btn-submit {
    font-size: 0.8rem;
    padding: 10px;
  }

  .demo-hint {
    font-size: 0.7rem;
  }
}
</style>