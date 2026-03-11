<template>
  <div class="student-dashboard">
    
    <div class="welcome-banner">
      <div class="container">
        <h1 class="welcome-title"> Halo, <span class="highlight">{{ studentName }}!</span> 👋</h1>
        <p>Selamat datang di Dashboard Siswa. Mari temukan potensi belajarmu!</p>
      </div>
    </div>

    <div class="chatbot-section container">
      <div class="card-box start-card">
        <div class="card-content">
          <div class="icon-area">🤖</div>
          <div class="text-area">
            <h3>Cek Gaya Belajar FSLSM</h3>
            <p>Jawab 44 pertanyaan sederhana untuk mengetahui apakah kamu tipe Visual, Auditori, atau lainnya.</p>
          </div>
          <button @click="goToChatbot" class="btn-start">
            📝 Mulai Tes Sekarang
          </button>
        </div>
      </div>
    </div>

    <div class="result-section container">
  <div class="card-box result-card">

    <div class="result-header">
      <h3>📌 Status & Hasil Saya</h3>
      <button class="btn-small" @click="loadMyData">🔄 Refresh</button>
    </div>

    <!-- Belum login -->
    <div v-if="errorText" class="alert error">
      ❌ {{ errorText }}
    </div>

    <!-- Loading -->
    <div v-else-if="loading" class="alert info">
      ⏳ Memuat data...
    </div>

    <!-- Belum isi kuesioner -->
    <div v-else-if="!sudahIsi" class="alert warning">
      📝 Kamu belum mengisi kuesioner. Klik tombol “Mulai Tes Sekarang”.
    </div>

    <!-- ⭐ BARU → Tutor belum menjalankan clustering -->
    <div v-else-if="analisisBelumAda" class="alert info">
      📊 Tutor belum menjalankan proses analisis clustering.
    </div>

    <!-- Sudah isi tapi belum ada hasil -->
    <div v-else-if="sudahIsi && !adaHasil" class="alert warning">
      ✅ Kuesioner sudah diisi. <strong>Hasil belum tersedia</strong> — tunggu tutor menjalankan analisis.
    </div>

    <!-- Sudah ada hasil -->
    <div v-else class="hasil-area">

      <div class="badge-success">
        ✅ Hasil tersedia (Update terakhir: {{ lastUpdated }})
      </div>

      <div class="hasil-grid">
        <div class="hasil-item" v-for="(h, i) in hasilList" :key="i">
          <div class="algo">{{ h.algoritma_display || h.algoritma }}</div>
          <div class="cluster">
            Cluster: <strong>{{ h.label_cluster }}</strong>
          </div>
          <div class="time">
            {{ formatDate(h.waktu_clustering) }}
          </div>
        </div>
      </div>

      <small class="hint">
        Catatan: Cluster ini adalah hasil pembagian kelompok belajar. Detail rekomendasi akan ditambahkan setelah finalisasi sistem.
      </small>

    </div>

  </div>
</div>

    <div class="info-section container">
      <h3>Apa itu FSLSM?</h3>
      <div class="info-grid">
        <div class="info-card">
          <span class="emoji">👀</span>
          <h4>Visual vs Verbal</h4>
          <p>Apakah kamu lebih suka gambar atau kata-kata?</p>
        </div>
        <div class="info-card">
          <span class="emoji">🏃</span>
          <h4>Active vs Reflective</h4>
          <p>Apakah kamu suka praktek langsung atau mikir dulu?</p>
        </div>
        <div class="info-card">
          <span class="emoji">🧩</span>
          <h4>Sensing vs Intuitive</h4>
          <p>Suka fakta nyata atau teori abstrak?</p>
        </div>
        <div class="info-card">
          <span class="emoji">📈</span>
          <h4>Sequential vs Global</h4>
          <p>Belajar bertahap atau langsung lompat ke gambaran besar?</p>
        </div>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()

// --- Nama siswa ---
const studentName = ref('Siswa')

// --- State ---
const loading = ref(false)
const errorText = ref('')
const sudahIsi = ref(false)
const adaHasil = ref(false)
const analisisBelumAda = ref(false)

const hasilList = ref([])
const lastUpdated = ref('-')

const API = `${import.meta.env.VITE_API_URL}/api/v1`

const formatDate = (dateString) => {
  if (!dateString) return '-'
  const d = new Date(dateString)
  return d.toLocaleString('id-ID', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const loadMyData = async () => {

  loading.value = true
  errorText.value = ''
  sudahIsi.value = false
  adaHasil.value = false
  analisisBelumAda.value = false
  hasilList.value = []
  lastUpdated.value = '-'

  const token = localStorage.getItem('userToken')

  if (!token) {
    errorText.value = 'Token tidak ditemukan. Silakan login ulang.'
    loading.value = false
    return
  }

  const headers = { Authorization: `Token ${token}` }

  // ========================
  // CEK SUDAH ISI KUESIONER
  // ========================
  try {
    await axios.get(`${API}/me/skor/`, { headers })
    sudahIsi.value = true
  } catch (e) {
    sudahIsi.value = false
    loading.value = false
    return
  }

  // ========================
  // AMBIL HASIL CLUSTERING
  // ========================
  try {

    const res = await axios.get(`${API}/me/hasil-cluster/`, { headers })

    if (Array.isArray(res.data) && res.data.length > 0) {

      hasilList.value = res.data
      adaHasil.value = true

      const latest = hasilList.value
        .map(x => x.waktu_clustering)
        .filter(Boolean)
        .sort()
        .slice(-1)[0]

      lastUpdated.value = latest ? formatDate(latest) : '-'

    } else {

      adaHasil.value = false

    }

  } catch (e) {

    if (e.response && e.response.status === 404) {

      analisisBelumAda.value = true
      adaHasil.value = false

    } else {

      errorText.value = 'Terjadi error mengambil hasil clustering'

    }

  } finally {

    loading.value = false

  }
}

const goToChatbot = () => {
  router.push('/chatbot')
}

onMounted(() => {

  const storedName = localStorage.getItem('userName')
  if (storedName) studentName.value = storedName

  loadMyData()

  // ⭐ AUTO REFRESH REALTIME
  setInterval(loadMyData, 15000)

})
</script>

<style scoped>
/* Banner Atas */
.welcome-banner {
  background: linear-gradient(135deg, #00BFA6 0%, #00a892 100%);
  color: white;
  padding: 60px 0 80px;
  text-align: center;
  border-radius: 0 0 30px 30px;
  margin-bottom: -50px;
}
.welcome-banner h1 { margin: 0; font-size: 2.5rem; }
.welcome-banner p { font-size: 1.1rem; opacity: 0.9; margin-top: 10px; }

/* Area Kartu Utama */
.chatbot-section {
  position: relative;
  z-index: 10;
  margin-bottom: 50px;
}

.card-box {
  background: white;
  border-radius: 20px;
  box-shadow: 0 10px 30px rgba(0,0,0,0.1);
  border: 1px solid #eee;
  padding: 40px; /* Padding lebih besar */
  text-align: center;
}

/* Style Khusus Kartu Mulai */
.start-card .icon-area { font-size: 4rem; margin-bottom: 20px; }
.start-card h3 { margin: 0 0 10px; color: #2C3E50; font-size: 1.5rem; }
.start-card p { color: #888; max-width: 500px; margin: 0 auto 30px; line-height: 1.6; }

/* Tombol Mulai */
.btn-start {
  background-color: #6C63FF;
  color: white;
  padding: 15px 40px;
  border: none;
  border-radius: 50px;
  font-size: 1.1rem;
  font-weight: bold;
  cursor: pointer;
  box-shadow: 0 4px 15px rgba(108, 99, 255, 0.4);
  transition: transform 0.2s, box-shadow 0.2s;
}
.btn-start:hover {
  transform: translateY(-3px);
  box-shadow: 0 8px 25px rgba(108, 99, 255, 0.5);
  background-color: #5a52d5;
}

/* Info Section (Sama seperti sebelumnya) */
.info-section { padding-bottom: 50px; }
.info-section h3 { text-align: center; margin-bottom: 30px; color: #2C3E50; }
.info-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; }
.info-card { background: white; padding: 20px; border-radius: 15px; text-align: center; border: 1px solid #f0f0f0; transition: transform 0.2s; }
.info-card:hover { transform: translateY(-5px); border-color: #00BFA6; }
.info-card .emoji { font-size: 2.5rem; display: block; margin-bottom: 10px; }
.info-card h4 { margin: 10px 0; color: #2C3E50; }
.info-card p { font-size: 0.9rem; color: #888; margin: 0; }

/* Style untuk Result Section */
.result-section { margin-bottom: 40px; }
.result-card { text-align: left; }

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
}
.result-header h3 { margin: 0; color: #2C3E50; }

.btn-small {
  background: #f0f0f0;
  border: none;
  padding: 8px 14px;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
}
.btn-small:hover { background: #e7e7e7; }

.alert {
  padding: 14px 16px;
  border-radius: 12px;
  border: 1px solid #eee;
}
.alert.info { background: #f3f4f6; color: #374151; }
.alert.warning { background: #fff7ed; color: #9a3412; border-color: #fed7aa; }
.alert.error { background: #fee2e2; color: #991b1b; border-color: #fecaca; }

.badge-success {
  background: #d1fae5;
  color: #065f46;
  padding: 10px 12px;
  border-radius: 10px;
  border: 1px solid #a7f3d0;
  margin-bottom: 15px;
  font-weight: 600;
}

.hasil-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 12px;
  margin-bottom: 10px;
}

.hasil-item {
  background: #ffffff;
  border: 1px solid #eee;
  border-radius: 14px;
  padding: 14px;
}

.algo { font-weight: 800; color: #6C63FF; margin-bottom: 6px; }
.cluster { color: #2C3E50; margin-bottom: 4px; }
.time { color: #888; font-size: 0.85rem; }

.hint { color: #888; display: block; margin-top: 10px; }

</style>