<template>
  <div class="auth-container">
    <div class="auth-card">
      
      <div class="auth-header">
        <h2>Buat Akun Baru</h2>
        <p>Pilih peranmu untuk memulai!</p>
      </div>

      <div class="role-selector">
        
        <div 
          class="role-option" 
          :class="{ active: form.role === 'siswa' }"
          @click="selectRole('siswa')"
        >
          <div class="icon">🎒</div>
          <span>Siswa</span>
        </div>

        <div 
          class="role-option" 
          :class="{ active: form.role === 'tutor' }"
          @click="selectRole('tutor')"
        >
          <div class="icon">👨‍🏫</div>
          <span>Tutor</span>
        </div>

      </div>

      <form @submit.prevent="handleRegister" class="auth-form">
        
        <div class="form-group">
          <label>Nama Lengkap</label>
          <input type="text" v-model="form.name" placeholder="Contoh: Rehana Putri" required />
        </div>

        <div class="form-group">
          <label>Email</label>
          <input type="email" v-model="form.email" placeholder="nama@email.com" required />
        </div>

        <div class="form-group">
          <label>Password</label>
          <input type="password" v-model="form.password" placeholder="Minimal 6 karakter" required />
        </div>

        <button type="submit" class="btn-submit" :class="form.role">
          Daftar sebagai {{ form.role === 'siswa' ? 'Siswa' : 'Tutor' }}
        </button>

      </form>

      <div class="auth-footer">
        <p>Sudah punya akun? <RouterLink to="/login">Masuk di sini</RouterLink></p>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import axios from 'axios';

const router = useRouter();

// Data Form
const form = ref({
  role: 'siswa',
  name: '',      // <-- NAMA LENGKAP (Akan dikirim sebagai 'name')
  email: '',
  password: '',
  sekolah: ''
});

const selectRole = (role) => {
  form.value.role = role;
};

// --- FUNGSI REGISTER YANG SUDAH DIPERBAIKI ---
const handleRegister = async () => {
  try {
    const url = `${import.meta.env.VITE_API_URL}/api/v1/auth/register/`;

    // ✅ validasi FE
    if (form.value.password.length < 6) {
      alert("❌ Password minimal 6 karakter.");
      return;
    }

    await axios.post(url, {
      email: form.value.email,
      password: form.value.password,
      role: form.value.role,
      sekolah: form.value.sekolah,
      first_name: form.value.name, // ✅ ganti dari "name" ke "first_name"
    });

    alert("✅ Registrasi Berhasil! Silakan Login.");
    router.push('/login');

  } catch (error) {
    console.error(error);

    // ✅ ambil error DRF dengan benar
    const data = error.response?.data;
    let pesan = "Gagal menghubungi server";

    if (data) {
      if (data.error) pesan = data.error;               // dari LoginView / backend
      else {
        const key = Object.keys(data)[0];               // dari serializer errors
        const val = data[key];
        pesan = Array.isArray(val) ? val[0] : String(val);
      }
    }

    alert("❌ Gagal Mendaftar: " + pesan);
  }
};
</script>

<style scoped>
/* Container Tengah */
.auth-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 80vh;
  padding: 20px;
}

.auth-card {
  background: white;
  width: 100%;
  max-width: 450px;
  padding: 40px;
  border-radius: 20px;
  box-shadow: 0 10px 40px rgba(0,0,0,0.08);
}

.auth-header { text-align: center; margin-bottom: 30px; }
.auth-header h2 { margin: 0 0 10px; color: var(--dark); }
.auth-header p { color: #888; margin: 0; }

/* Role Selector Style */
.role-selector {
  display: flex;
  gap: 15px;
  margin-bottom: 30px;
}

.role-option {
  flex: 1;
  border: 2px solid #eee;
  border-radius: 12px;
  padding: 15px;
  text-align: center;
  cursor: pointer;
  transition: all 0.2s;
  opacity: 0.6;
}

.role-option .icon { font-size: 2rem; margin-bottom: 5px; }
.role-option span { font-weight: bold; display: block; }

/* Efek Aktif (Penting!) */
.role-option.active {
  opacity: 1;
  border-color: var(--primary-purple);
  background-color: #f4f3ff;
  transform: scale(1.05);
  box-shadow: 0 4px 10px rgba(108, 99, 255, 0.2);
}

/* Jika role tutor yang aktif, warnanya beda dikit biar keren */
.role-option:nth-child(2).active {
  border-color: #2C3E50; /* Warna gelap tutor */
  background-color: #ebf1f5;
  box-shadow: 0 4px 10px rgba(44, 62, 80, 0.2);
}

/* Form Styles */
.form-group { margin-bottom: 20px; }
.form-group label { display: block; margin-bottom: 8px; font-weight: 600; color: var(--dark); }
.form-group input {
  width: 100%;
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 1rem;
  box-sizing: border-box; /* Agar padding gak bikin lebar */
}
.form-group input:focus { outline: none; border-color: var(--primary-purple); }

.btn-submit {
  width: 100%;
  padding: 15px;
  border: none;
  border-radius: 8px;
  color: white;
  font-weight: bold;
  font-size: 1rem;
  cursor: pointer;
  transition: background 0.3s;
  background-color: var(--primary-purple); /* Default Siswa */
}

.btn-submit.tutor {
  background-color: #2C3E50; /* Warna Tombol Tutor */
}

.btn-submit:hover { opacity: 0.9; }

.auth-footer { margin-top: 20px; text-align: center; font-size: 0.9rem; }
.auth-footer a { color: var(--primary-purple); text-decoration: none; font-weight: bold; }
</style>