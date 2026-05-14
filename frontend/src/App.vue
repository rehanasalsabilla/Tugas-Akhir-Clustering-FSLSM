<script setup>
import { RouterLink, RouterView, useRoute, useRouter } from 'vue-router'
import { ref, computed, onMounted, onUnmounted } from 'vue'
import axios from 'axios'


const route = useRoute()
const router = useRouter()

// State User
const userRole = ref('guest')
const authReady = ref(false)

const checkAuth = async () => {

  const token =
    localStorage.getItem('userToken')

  // ambil role lokal dulu
  userRole.value =
    localStorage.getItem('userRole')
    || 'guest'

  authReady.value = false
  if (!token) {

    userRole.value = 'guest'
    authReady.value = true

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

    userRole.value = res.data.role
    authReady.value = true

  }
  catch (error) {

    console.log("Token invalid")

    localStorage.removeItem('userToken')
    localStorage.removeItem('userRole')
    localStorage.removeItem('userName')

    userRole.value = 'guest'
    authReady.value = true
  }
}

const syncAuth = () => {

  userRole.value =
    localStorage.getItem('userRole')
    || 'guest'

}

// Cek saat aplikasi pertama kali load
onMounted(() => {
 window.addEventListener(
    'auth-changed',
    syncAuth
  )
  
  checkAuth()

})

onUnmounted(() => {

  window.removeEventListener(
    'auth-changed',
    syncAuth
  )

})

// Fungsi Logout (Yang Diperbaiki)
const handleLogout = () => {

  localStorage.removeItem('userToken')
  localStorage.removeItem('userRole')
  localStorage.removeItem('userName')

  userRole.value = 'guest'

  window.dispatchEvent(
    new Event('auth-changed')
  )

  router.push('/')

}

// Opsional: Sembunyikan Navbar di halaman Login/Register biar bersih
const showNavbar = computed(() => {
  return !['login', 'register'].includes(route.name)
})
</script>

<template>
  <div id="app-layout">
    
    <header
      class="main-header"
      v-if="showNavbar && authReady">
      <div class="container header-content">
        <RouterLink to="/" class="logo">
           <img src="@/assets/logo_it.png" alt="Genza Education" />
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
            <button class="btn-logout" @click="handleLogout">Keluar</button>
          </template>

          <template v-if="userRole === 'admin'">

            <RouterLink
              to="/admin"
              class="nav-link"
            >
              Dashboard Admin
            </RouterLink>

            <button
              class="btn-logout"
              @click="handleLogout"
            >
              Keluar
            </button>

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
  --primary-dark: #011638;
  --primary: #0D21A1;
  --background: #EFF0F2;
  --accent: #EEC643;
  --text-dark: #141414;
  --white: #ffffff;
}

body {
  margin: 0;
  font-family: 'Segoe UI', sans-serif;
  background-color: var(--background);
  color: var(--text-dark);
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

.logo img {
  height: 45px;
  object-fit: contain;
}

.brand-text { display: flex; flex-direction: column; line-height: 1.1; }
.brand-text .main { font-weight: 800; font-size: 1.2rem; color: var(--primary-purple); }
.brand-text .sub { font-size: 0.9rem; color: var(--fun-teal); letter-spacing: 1px; }

.main-nav { display: flex; gap: 20px; align-items: center; }

.nav-link {
  text-decoration: none;
  color: var(--text-dark);
  font-weight: 600;
  transition: color 0.3s;
}

.nav-link:hover,
.router-link-active {
  color: var(--primary);
}

.btn-register {
  background-color: var(--primary);
  color: white;
  padding: 8px 20px;
  border-radius: 20px;
  text-decoration: none;
  font-weight: bold;
  transition: all 0.2s;
}

.btn-register:hover {
  background-color: var(--primary-dark);
  transform: scale(1.05);
}

.btn-logout {
  background: none;
  border: 1px solid var(--accent);
  color: var(--accent);
  padding: 5px 15px;
  border-radius: 5px;
  cursor: pointer;
  font-family: inherit;
  font-weight: 600;
}

.btn-logout:hover {
  background: var(--accent);
  color: var(--text-dark);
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