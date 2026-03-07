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
    const response = await axios.post(`${import.meta.env.VITE_API_URL}/api/v1/auth/login/`, {
      email: email.value,
      password: password.value
    });

    const userData = response.data;

    localStorage.setItem('userToken', userData.token);
    localStorage.setItem('userRole', userData.role);
    localStorage.setItem('userName', userData.nama);

    window.dispatchEvent(new Event('storage')); 

    alert(`✅ Login Berhasil! Halo, ${userData.nama}`);

    if (userData.role === 'siswa') {
      router.push('/siswa');
    } else {
      router.push('/tutor');
    }

  } catch (error) {
    console.error(error);
    const pesan = error.response?.data?.error || "Email atau Password salah!";
    alert("❌ Login Gagal: " + pesan);
  }
};
</script>

<style scoped>
/* Gunakan style yang mirip dengan Register agar konsisten */
.auth-container { display: flex; justify-content: center; align-items: center; min-height: 80vh; padding: 20px; }
.auth-card { background: white; width: 100%; max-width: 400px; padding: 40px; border-radius: 20px; box-shadow: 0 10px 40px rgba(0,0,0,0.08); }
.auth-header { text-align: center; margin-bottom: 30px; }
.auth-header h2 { margin: 0 0 10px; color: var(--dark); }
.auth-header p { color: #888; margin: 0; }

.form-group { margin-bottom: 20px; }
.form-group label { display: block; margin-bottom: 8px; font-weight: 600; color: #2C3E50; }
.form-group input { width: 100%; padding: 12px; border: 1px solid #ddd; border-radius: 8px; box-sizing: border-box; }
.form-group input:focus { outline: none; border-color: #6C63FF; }

.btn-submit { width: 100%; padding: 15px; border: none; border-radius: 8px; color: white; font-weight: bold; cursor: pointer; background-color: #6C63FF; transition: background 0.3s; }
.btn-submit:hover { background-color: #5a52d5; }

.auth-footer { margin-top: 20px; text-align: center; font-size: 0.9rem; }
.auth-footer a { color: #6C63FF; text-decoration: none; font-weight: bold; }

.demo-hint { background: #fff3cd; padding: 10px; border-radius: 8px; margin-top: 20px; font-size: 0.85rem; color: #856404; text-align: center; border: 1px solid #ffeeba; }
</style>