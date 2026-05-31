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
            <p>
              Jawab 44 pertanyaan sederhana untuk mengetahui
              kecenderungan gaya belajar berdasarkan model FSLSM.
            </p>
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
      📊 Tutor belum menjalankan analisis gaya belajar siswa.
    </div>

    <!-- Sudah isi tapi belum ada hasil -->
    <div v-else-if="sudahIsi && !adaHasil" class="alert warning">
      ✅ Kuesioner sudah diisi. <strong>Hasil belum tersedia</strong> — tunggu tutor menjalankan analisis.
    </div>

    <!-- Sudah ada hasil -->
    <div v-else class="hasil-area">

      <div class="badge-success">
        ✅ Hasil analisis gaya belajar tersedia
      </div>
      
      <div class="hasil-final-card">

        <div class="result-emoji">
          🎓
        </div>

      <div class="cluster-badge">
        {{
          hasil.cluster_name === 'Kelas -1'
            ? 'Tidak Terklasifikasi'
            : hasil.cluster_name
        }}
      </div>

      <h3 class="learning-label">
        {{
          hasil.label_gaya_belajar
          || hasil.profile?.label
          || hasil.label
          || 'Belum memiliki label gaya belajar spesifik'
        }}
      </h3>

      <div class="desc-box">
        <h4>📘 Interpretasi Gaya Belajar</h4>
        <p>{{ hasil.interpretasi }}</p>
      </div>

      <div class="rekom-box">
        <h4>🎯 Rekomendasi Belajar</h4>
        <p>{{ hasil.rekomendasi }}</p>
      </div>

    </div>

    <small class="hint">
      Hasil ini membantu memahami kecenderungan gaya belajar
      agar proses belajar menjadi lebih efektif.
    </small>

    </div>

  </div>
</div>

    <div class="info-section container">
      <h2>Apa itu FSLSM?</h2>
      <p class="fslsm-desc">
      FSLSM (Felder-Silverman Learning Style Model) merupakan model yang
      digunakan untuk mengidentifikasi kecenderungan gaya belajar seseorang.
      Hasil yang ditampilkan pada dashboard menunjukkan kombinasi karakteristik
      belajar yang paling dominan berdasarkan jawaban kuesioner yang telah Anda isi.
      </p>
      <div class="info-grid">
        <div class="info-card">
          <span class="emoji">👀</span>
          <h4>Visual vs Verbal</h4>
          <p>Visual → lebih mudah memahami gambar, diagram, video, dan ilustrasi.</p>
          <p>Verbal → lebih mudah memahami teks, penjelasan lisan, dan kata-kata.</p>
        </div>
        <div class="info-card">
          <span class="emoji">🏃</span>
          <h4>Active vs Reflective</h4>
          <p>Active → belajar melalui praktik, diskusi, dan aktivitas langsung.</p>
          <p>Reflective → belajar melalui pemikiran, refleksi, dan analisis.</p>
        </div>
        <div class="info-card">
          <span class="emoji">🧩</span>
          <h4>Sensing vs Intuitive</h4>
          <p>Sensing → menyukai fakta konkret, contoh nyata, dan latihan praktis.</p>
          <p>Intuitive → lebih suka teori abstrak, konsep, dan ide-ide baru.</p>
        </div>
        <div class="info-card">
          <span class="emoji">📈</span>
          <h4>Sequential vs Global</h4>
          <p>Sequential → memahami materi secara bertahap dan terstruktur.</p>
          <p>Global → memahami materi sebagai keseluruhan sebelum masuk ke detail.</p>
        </div>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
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

const hasil = ref(null)
let refreshInterval = null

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
  hasil.value = null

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
    await axios.get(`${API}/student/skor/`, { headers })
    sudahIsi.value = true
  } catch (e) {
    sudahIsi.value = false
    loading.value = false
    return
  }

  // ========================
  // AMBIL Hasil Analisis Gaya Belajar
  // ========================
  try {

    const res = await axios.get(`${API}/student/clustering/`, { headers })

      if (res.data) {

    hasil.value = res.data

    adaHasil.value = true

  } else {

    adaHasil.value = false
  }

  } catch (e) {

    if (e.response && e.response.status === 404) {

      analisisBelumAda.value = true
      adaHasil.value = false

    } else {

      errorText.value = 'Terjadi error mengambil Hasil Analisis Gaya Belajar'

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
  refreshInterval = setInterval(
    loadMyData,
    30000
  )

})

// ✅ Cleanup saat komponen dihancurkan
onUnmounted(() => {
  if (refreshInterval) {
    clearInterval(refreshInterval)
  }
})
</script>

<style scoped>
/* ===== Banner ===== */
.welcome-banner {
  background: linear-gradient(135deg, var(--primary) 0%, var(--primary-dark) 100%);
  color: white;
  padding: 60px 0 80px;
  text-align: center;
  border-radius: 0 0 30px 30px;
  margin-bottom: -50px;
}

.welcome-banner h1 {
  margin: 0;
  font-size: 2.4rem;
}

.welcome-banner p {
  font-size: 1.1rem;
  opacity: 0.9;
  margin-top: 10px;
}

/* ===== Card Container ===== */
.chatbot-section {
  position: relative;
  z-index: 10;
  margin-bottom: 50px;
}

.hasil-final-card {
  text-align: center;
}

.result-emoji {
  font-size: 3rem;
  margin-bottom: 10px;
}

.card-box {
  background: var(--white);
  border-radius: 16px;
  box-shadow: 0 10px 30px rgba(0,0,0,0.06);
  border: 1px solid #eee;
  padding: 35px;
  text-align: center;
  transition: 0.3s;
}

.card-box:hover {
  transform: translateY(-3px);
}

/* ===== Start Card ===== */
.start-card .icon-area {
  font-size: 3.5rem;
  margin-bottom: 15px;
}

.start-card h3 {
  margin: 0 0 10px;
  color: var(--text-dark);
  font-size: 1.4rem;
}

.start-card p {
  color: #777;
  max-width: 500px;
  margin: 0 auto 25px;
  line-height: 1.6;
}

/* ===== Button ===== */
.btn-start {
  background-color: var(--primary);
  color: white;
  padding: 14px 35px;
  border: none;
  border-radius: 50px;
  font-size: 1rem;
  font-weight: bold;
  cursor: pointer;
  box-shadow: 0 4px 15px rgba(13, 33, 161, 0.3);
  transition: all 0.2s;
}

.btn-start:hover {
  transform: translateY(-3px);
  background-color: var(--primary-dark);
}

/* ===== Result Section ===== */
.result-section {
  margin-bottom: 40px;
}

.result-card {
  text-align: left;
}

/* Header */
.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
}

.result-header h3 {
  margin: 0;
  color: var(--text-dark);
}

/* Button kecil */
.btn-small {
  background: var(--background);
  border: none;
  padding: 8px 14px;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
}

.btn-small:hover {
  background: #e5e7eb;
}

/* Alerts */
.alert {
  padding: 14px 16px;
  border-radius: 12px;
  border: 1px solid #eee;
}

.alert.info {
  background: #f3f4f6;
  color: #374151;
}

.alert.warning {
  background: #fff9e6;
  color: #8a6d1f;
  border-color: #ffe08a;
}

.alert.error {
  background: #fee2e2;
  color: #991b1b;
  border-color: #fecaca;
}

/* Badge success */
.badge-success {
  background: #eef2ff;
  color: var(--primary-dark);
  padding: 10px 12px;
  border-radius: 10px;
  border: 1px solid #c7d2fe;
  margin-bottom: 15px;
  font-weight: 600;
}

.hint {
  color: #888;
  display: block;
  margin-top: 10px;
}

/* ===== Info Section ===== */
.info-section {
  padding-bottom: 50px;
}

.info-section h3 {
  text-align: center;
  margin-bottom: 30px;
  color: var(--text-dark);
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
}

.info-card {
  background: white;
  padding: 20px;
  border-radius: 14px;
  text-align: center;
  border: 1px solid #f0f0f0;
  transition: 0.2s;
}

.info-card:hover {
  transform: translateY(-5px);
  border-color: var(--primary);
}

.info-card .emoji {
  font-size: 2.2rem;
  display: block;
  margin-bottom: 10px;
}

.info-card h4 {
  margin: 10px 0;
  color: var(--text-dark);
}

.info-card p {
  font-size: 0.9rem;
  color: #777;
  margin: 6px 0;
  line-height: 1.5;
}

/* ===================================================== */
/* =============== RESPONSIVE TAMBAHAN ================== */
/* ===================================================== */

/* ===== Tablet (<= 768px) ===== */
@media (max-width: 768px) {

  .welcome-banner {
    padding: 40px 0 60px;
  }

  .welcome-banner h1 {
    font-size: 2rem;
  }

  .welcome-banner p {
    font-size: 1rem;
  }

  .card-box {
    padding: 25px;
  }

  .start-card .icon-area {
    font-size: 2.8rem;
  }

  .start-card h3 {
    font-size: 1.2rem;
  }

  .btn-start {
    padding: 12px 25px;
    font-size: 0.9rem;
  }

  .result-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }

  .info-grid {
    gap: 15px;
  }

  .info-card {
    padding: 18px;
  }
}


/* ===== Mobile (<= 480px) ===== */
@media (max-width: 480px) {

  .welcome-banner {
    padding: 30px 0 50px;
    border-radius: 0 0 20px 20px;
  }

  .welcome-banner h1 {
    font-size: 1.6rem;
  }

  .welcome-banner p {
    font-size: 0.9rem;
  }

  .card-box {
    padding: 20px;
  }

  .start-card .icon-area {
    font-size: 2.3rem;
  }

  .start-card h3 {
    font-size: 1.1rem;
  }

  .start-card p {
    font-size: 0.9rem;
  }

  .btn-start {
    width: 100%;
    padding: 12px;
    font-size: 0.9rem;
  }

  .result-header h3 {
    font-size: 1rem;
  }

  .btn-small {
    font-size: 0.8rem;
    padding: 6px 10px;
  }

  .alert {
    font-size: 0.85rem;
  }

  .info-section h3 {
    font-size: 1.2rem;
  }

  .info-grid {
    grid-template-columns: 1fr;
  }

  .info-card {
    padding: 15px;
  }

  .info-card h4 {
    font-size: 1rem;
  }

  .info-card p {
    font-size: 0.85rem;
  }
}


/* ===== Mobile Kecil (<= 360px) ===== */
@media (max-width: 360px) {

  .welcome-banner h1 {
    font-size: 1.4rem;
  }

  .welcome-banner p {
    font-size: 0.8rem;
  }

  .btn-start {
    font-size: 0.8rem;
    padding: 10px;
  }

  .info-card p {
    font-size: 0.8rem;
  }
}


.learning-label {
  font-size: 1.8rem;
  margin-bottom: 20px;
  color: var(--primary);
}

.desc-box,
.rekom-box {
  background: #f9fafb;
  padding: 18px;
  border-radius: 12px;
  margin-top: 14px;
}

.desc-box h4,
.rekom-box h4 {
  margin-top: 0;
  margin-bottom: 10px;
}

</style>