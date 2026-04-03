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
/* ===== Container ===== */
.auth-container {
  display: flex;
  justify-content: center;
  align-items: flex-start;
  min-height: 80vh;
  padding: 40px 20px;
  background-color: var(--background);
}

/* ===== Card ===== */
.auth-card {
  background: var(--white);
  width: 100%;
  max-width: 450px;
  padding: 40px;
  border-radius: 16px;
  box-shadow: 0 10px 30px rgba(0,0,0,0.06);
  transition: 0.3s;

  max-height: 90vh;
  overflow-y: auto;
}

.auth-card:hover {
  transform: translateY(-3px);
}

/* ===== Header ===== */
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

/* ===== Role Selector ===== */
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
  transition: all 0.25s ease;
  opacity: 0.7;
  background: #fafafa;
}

.role-option .icon {
  font-size: 2rem;
  margin-bottom: 5px;
}

.role-option span {
  font-weight: bold;
  color: var(--text-dark);
}

/* Active (Siswa default) */
.role-option.active {
  opacity: 1;
  border-color: var(--primary);
  background-color: #eef1ff;
  transform: scale(1.05);
  box-shadow: 0 4px 12px rgba(13, 33, 161, 0.15);
}

/* Tutor Active */
.role-option:nth-child(2).active {
  border-color: var(--accent);
  background-color: #fff9e6;
  box-shadow: 0 4px 12px rgba(238, 198, 67, 0.25);
}

/* ===== Form ===== */
.auth-form {
  padding-bottom: 20px;
}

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
  font-size: 1rem;
  box-sizing: border-box;
  transition: 0.2s;
}

.form-group input:focus {
  outline: none;
  border-color: var(--primary);
  box-shadow: 0 0 0 2px rgba(13, 33, 161, 0.1);
}

/* ===== Button ===== */
.btn-submit {
  width: 100%;
  padding: 14px;
  margin-top: 10px;
  border: none;
  border-radius: 10px;
  font-size: 1rem;
  font-weight: bold;
  color: white;
  cursor: pointer;
  transition: all 0.2s;

  background-color: var(--primary);
}

/* Hover umum */
.btn-submit:hover {
  transform: translateY(-2px);
  opacity: 0.95;
}

/* Role-specific styling */
.btn-submit.siswa {
  background-color: var(--primary);
}

.btn-submit.siswa:hover {
  background-color: var(--primary-dark);
}

.btn-submit.tutor {
  background-color: var(--primary-dark);
}

.btn-submit.tutor:hover {
  opacity: 0.9;
}

/* ===== Footer ===== */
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

/* ===================================================== */
/* =============== RESPONSIVE TAMBAHAN ================== */
/* ===================================================== */

/* ===== Tablet (<= 768px) ===== */
@media (max-width: 768px) {

  .auth-container {
    padding: 20px;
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

  .role-selector {
    gap: 10px;
  }

  .role-option {
    padding: 12px;
  }

  .role-option .icon {
    font-size: 1.6rem;
  }

  .form-group input {
    padding: 10px;
    font-size: 0.95rem;
  }

  .btn-submit {
    padding: 12px;
    font-size: 0.95rem;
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

  /* role jadi vertikal */
  .role-selector {
    flex-direction: column;
    gap: 10px;
  }

  .role-option {
    width: 100%;
    padding: 10px;
  }

  .role-option .icon {
    font-size: 1.4rem;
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
}
</style>