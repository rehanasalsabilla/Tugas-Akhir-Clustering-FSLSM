<script setup>
import { RouterLink, RouterView, useRoute, useRouter } from 'vue-router'
import { ref, computed, onMounted, watch } from 'vue'
import axios from 'axios'


const route = useRoute()
const router = useRouter()

// State User
const userRole = ref('guest')

const checkAuth = async () => {

  const token = localStorage.getItem('userToken')

  // tidak ada token → guest
  if (!token) {
    userRole.value = 'guest'
    return
  }

  try {

    const res = await axios.get(
      `${import.meta.env.VITE_API_URL}/api/v1/auth/check/`,
      {
        headers: {
          Authorization: `Token ${token}`
        }
      }
    )

    // ✅ token valid → pakai role backend
    userRole.value = res.data.role

  } catch (error) {

    console.log("Token invalid → auto logout")

    // ❌ token tidak valid
    localStorage.removeItem('userToken')
    localStorage.removeItem('userRole')
    localStorage.removeItem('userName')

    userRole.value = 'guest'
  }
}

// Cek saat aplikasi pertama kali load
onMounted(() => {
  checkAuth()
})

// Cek ulang setiap pindah halaman
watch(route, () => {
  checkAuth()
})

// Fungsi Logout (Yang Diperbaiki)
const handleLogout = () => {
  // 1. Hapus SEMUA data sesi (Token, Role, Nama)
  localStorage.removeItem('userToken')
  localStorage.removeItem('userRole')
  localStorage.removeItem('userName')
  
  // 2. Reset state lokal
  userRole.value = 'guest'

  // 3. Pindah ke halaman login
  router.push('/')
}

// Opsional: Sembunyikan Navbar di halaman Login/Register biar bersih
const showNavbar = computed(() => {
  return !['login', 'register'].includes(route.name)
})
</script>

<template>
  <div id="app-layout">
    
    <header class="main-header" v-if="showNavbar">
      <div class="container header-content">
        <RouterLink to="/" class="logo">
          <span class="icon">🚀</span>
          <div class="brand-text">
            <span class="main">Bimbel</span>
            <span class="sub">Pintar</span>
          </div>
        </RouterLink>

        <nav class="main-nav">
          
          <template v-if="userRole === 'guest'">
            <RouterLink to="/" class="nav-link">Home</RouterLink>
            <RouterLink to="/login" class="nav-link">Masuk</RouterLink>
            <RouterLink to="/register" class="btn-register">Daftar Sekarang</RouterLink>
          </template>

          <template v-if="userRole === 'siswa'">
            <RouterLink to="/siswa" class="nav-link">Beranda Siswa</RouterLink>
            
            <RouterLink to="/chatbot" class="nav-link">📝 Kuesioner</RouterLink>
            
            <button class="btn-logout" @click="handleLogout">Keluar</button>
          </template>

          <template v-if="userRole === 'tutor'">
            <RouterLink to="/tutor" class="nav-link">Dashboard</RouterLink>
            <RouterLink to="/tutor/analisis" class="nav-link">Analisis</RouterLink>
            <button class="btn-logout" @click="handleLogout">Keluar</button>
          </template>

        </nav>
      </div>
    </header>

    <main class="main-content">
      <RouterView />
    </main>

    <footer class="main-footer">
      <p>&copy; 2026 Penelitian Tugas Akhir - Komparasi Clustering FSLSM</p>
    </footer>

  </div>
</template>

<style>
/* --- SAYA PERTAHANKAN CSS KAMU KARENA SUDAH BAGUS --- */
:root {
  --primary-purple: #6C63FF;
  --fun-teal: #00BFA6;
  --dark: #2C3E50;
  --light-bg: #F9FBFD;
  --white: #ffffff;
}

body {
  margin: 0;
  font-family: 'Segoe UI', sans-serif;
  background-color: var(--light-bg);
  color: var(--dark);
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

/* Header Style */
.main-header {
  background: var(--white);
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
  position: sticky;
  top: 0;
  z-index: 100;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 70px;
}

.logo {
  text-decoration: none;
  display: flex;
  align-items: center;
  gap: 10px;
}

.logo .icon { font-size: 2rem; }
.brand-text { display: flex; flex-direction: column; line-height: 1.1; }
.brand-text .main { font-weight: 800; font-size: 1.2rem; color: var(--primary-purple); }
.brand-text .sub { font-size: 0.9rem; color: var(--fun-teal); letter-spacing: 1px; }

.main-nav { display: flex; gap: 20px; align-items: center; }

.nav-link {
  text-decoration: none;
  color: var(--dark);
  font-weight: 600;
  transition: color 0.3s;
}
.nav-link:hover, .router-link-active { 
  color: var(--primary-purple); /* Tambahan: Biar menu aktif berwarna ungu */
}

.btn-register {
  background-color: var(--primary-purple);
  color: white;
  padding: 8px 20px;
  border-radius: 20px;
  text-decoration: none;
  font-weight: bold;
  transition: transform 0.2s;
}
.btn-register:hover { transform: scale(1.05); background-color: #5a52d5; }

.btn-logout {
  background: none; border: 1px solid #ff4757; color: #ff4757;
  padding: 5px 15px; border-radius: 5px; cursor: pointer;
  font-family: inherit; font-weight: 600;
}
.btn-logout:hover {
  background: #ff4757; color: white;
}

/* Content Area */
.main-content { min-height: 80vh; padding-top: 20px; }

/* Footer */
.main-footer {
  text-align: center;
  padding: 20px;
  color: #888;
  font-size: 0.9rem;
  border-top: 1px solid #eee;
}
</style>