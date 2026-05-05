import { createRouter, createWebHistory } from 'vue-router'

// Import semua halaman (Views)
import HomeView from '../views/HomeView.vue'
import LoginView from '../views/LoginView.vue'
import RegisterView from '../views/RegisterView.vue'
import StudentHome from '../views/StudentHome.vue'
import MentorDashboard from '../views/MentorDashboard.vue'
import Chatbot from '../views/Chatbot.vue'
// import MentorAnalysis from '../views/MentorAnalysis.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView
    },
    {
      path: '/login',
      name: 'login',
      component: LoginView
    },
    {
      path: '/register',
      name: 'register',
      component: RegisterView
    },

    // Area Siswa
    {
      path: '/siswa',
      name: 'student-home',
      component: StudentHome,
      meta: { requiresAuth: true, role: 'siswa' }
    },

    // Area Mentor
    {
      path: '/tutor',
      name: 'mentor-dashboard',
      component: MentorDashboard,
      meta: { requiresAuth: true, role: 'tutor' }
    },

    // Area Chatbot
    {
      path: '/chatbot',
      name: 'chatbot',
      component: Chatbot,
      meta: { requiresAuth: true, role: 'siswa' }
    },

    // {
    //   path: '/tutor/analisis',
    //   name: 'mentor-analysis',
    //   component: MentorAnalysis,
    //   meta: { requiresAuth: true, role: 'tutor' }
    // },
  ]
})

/* ================= ROUTE GUARD ================= */
router.beforeEach((to, from, next) => {

  const token = localStorage.getItem('userToken')
  const role = localStorage.getItem('userRole')

  // === Belum login ===
  if (to.meta.requiresAuth && !token) {
    return next('/login')
  }

  // === Guard khusus siswa ===
  if (to.meta.role === 'siswa' && role !== 'siswa') {
    return next('/')
  }

  // === Guard khusus tutor ===
  if (to.meta.role === 'tutor' && role !== 'tutor') {
    return next('/')
  }

  next()
})

export default router