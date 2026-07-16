<template>
  <div class="dashboard-container container">
    
    <!-- HEADER -->
    <div class="dashboard-header">
      <div class="header-text">
        <h1>👋 Dashboard Tutor</h1>
        <p>Kelola data siswa dan analisis kelompok gaya belajar siswa.</p>
      </div>
      <div class="user-profile">
        <div class="avatar">👨‍🏫</div>
        <div class="info">
          <span class="name">Tutor Admin</span>
          <span class="role">Administrator</span>
        </div>
      </div>
    </div>

    <!-- TABS -->
    <div class="tabs">
      <button 
        v-for="tab in ['Overview', 'Data Siswa', 'Hasil Kelas']"
        :key="tab"
        :class="{ active: currentTab === tab }"
        @click="currentTab = tab"
      >
        {{ tab }}
      </button>
    </div>

    <!-- ===================== OVERVIEW ===================== -->
    <div v-if="currentTab === 'Overview'" class="tab-content fade-in">
      <div class="stats-grid">

        <div class="stat-card purple">
          <h3>Total Siswa</h3>
          <div class="number">{{ totalSiswa }}</div>
          <small>Data responden masuk</small>
        </div>

        <div class="stat-card orange">
          <h3>Jumlah Kelas</h3>

          <div class="status-display">
            <span
              class="status-badge"
            >
              {{ analysisResult?.summary?.total_cluster || 0 }} Kelas
            </span>
          </div>
        </div>
      </div>

      <!-- ===================== FSLSM GUIDE ===================== -->
      <div class="guide-card">

        <div class="guide-header">

          <h3>📘 Panduan Dimensi FSLSM</h3>

          <p>
            Penjelasan singkat karakteristik tiap dimensi gaya belajar
            berdasarkan model Felder-Silverman Learning Style Model (FSLSM).
          </p>

        </div>

        <div class="table-responsive">

          <table class="data-table">

            <thead>
              <tr>
                <th>Dimensi</th>
                <th>Tipe</th>
                <th>Karakteristik</th>
              </tr>
            </thead>

            <tbody>

              <tr>
                <td>Processing</td>
                <td><strong>Active</strong></td>
                <td>
                  Belajar melalui praktik, diskusi, dan aktivitas langsung.
                </td>
              </tr>

              <tr>
                <td>Processing</td>
                <td><strong>Reflective</strong></td>
                <td>
                  Memahami materi melalui refleksi dan pemikiran mandiri.
                </td>
              </tr>

              <tr>
                <td>Perception</td>
                <td><strong>Sensing</strong></td>
                <td>
                  Menyukai fakta konkret, latihan praktis, dan contoh nyata.
                </td>
              </tr>

              <tr>
                <td>Perception</td>
                <td><strong>Intuitive</strong></td>
                <td>
                  Menyukai konsep abstrak, teori, dan eksplorasi ide baru.
                </td>
              </tr>

              <tr>
                <td>Input</td>
                <td><strong>Visual</strong></td>
                <td>
                  Mudah memahami diagram, gambar, video, dan ilustrasi.
                </td>
              </tr>

              <tr>
                <td>Input</td>
                <td><strong>Verbal</strong></td>
                <td>
                  Lebih nyaman belajar melalui teks dan penjelasan verbal.
                </td>
              </tr>

              <tr>
                <td>Understanding</td>
                <td><strong>Sequential</strong></td>
                <td>
                  Memahami materi secara bertahap dan terstruktur.
                </td>
              </tr>

              <tr>
                <td>Understanding</td>
                <td><strong>Global</strong></td>
                <td>
                  Memahami gambaran besar terlebih dahulu sebelum detail.
                </td>
              </tr>

            </tbody>

          </table>

        </div>

      </div>

    </div>

    <!-- ===================== DATA SISWA ===================== -->
    <div v-if="currentTab === 'Data Siswa'" class="tab-content fade-in">
      <div class="card-box">
        <div class="box-header">
          <h3>📂 Data Mentah Responden</h3>
          <button @click="fetchData" class="btn-small">🔄 Refresh Data</button>
        </div>
        
        <div class="table-responsive">
          <table class="data-table">
            <thead>
              <tr>
                <th>No</th>
                <th>Nama</th>
                <th>Email</th>
                <th>Tanggal Pengisian</th>
                <th>Status</th>
              </tr>
            </thead>

            <tbody>
              <tr v-if="loading">
                <td colspan="5" class="text-center">⏳ Sedang memuat data...</td>
              </tr>
              
              <tr v-else-if="studentData.length === 0">
                <td colspan="5" class="text-center empty-state">
                  Belum ada siswa yang mengisi kuesioner.
                </td>
              </tr>

              <tr v-else v-for="(item, index) in studentData" :key="item.id">
                <td>{{ index + 1 }}</td>
                <td><strong>{{ item.user.nama }}</strong></td>
                <td>{{ item.user.email }}</td>
                <td>{{ formatDate(item.tanggal_isi) }}</td>
                <td><span class="status-done">✅ Sudah Isi</span></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- ===================== Analisis Gaya Belajar ===================== -->
   <div v-if="currentTab === 'Hasil Kelas'" class="tab-content fade-in">
      
      <!-- CONTROL -->
      <div class="control-panel">
        <div class="text">
          <h3>📊 Hasil Pembagian Kelas</h3>
          <p>Lihat hasil pembagian kelas belajar siswa berdasarkan gaya belajar.</p>
        </div>

        <div class="actions">
          <button @click="runAnalysis" class="btn-run" :disabled="isAnalyzing">
            {{ isAnalyzing ? '⏳ Sedang Menganalisis...' : '▶ Jalankan Analisis' }}
          </button>

          <!-- ✅ FIX: tombol selalu ada -->
          <button
            @click="showVisualization = !showVisualization"
            class="btn-secondary"
          >
            📊 {{ showVisualization ? 'Sembunyikan Visualisasi' : 'Visualisasi Analisis' }}
          </button>
        </div>
      </div>

      <div v-if="isAnalyzing" class="analysis-loading">
        <div class="loader"></div>
        <p>Sedang menjalankan analisis clustering...</p>
      </div>

      <!-- ALERT -->
      <div v-if="analysisResult" class="results-area">
        <div class="alert-success">
          ✅ <strong>Analisis selesai!</strong>
          Hasil clustering gaya belajar siswa berhasil dibuat.
        </div>
      </div>

      <!-- ================= REGROUPING PANEL ================= -->
      <div v-if="analysisResult" class="regroup-panel">

        <div class="regroup-header">
          <div class="regroup-text">
            <h4>🎯 Bagi ke Sejumlah Kelas Sesuai Kapasitas</h4>
            <p>
              Sistem menghasilkan <strong>{{ originalClusterCount }} kelompok alami</strong>
              berdasarkan struktur gaya belajar. Anda dapat menyesuaikan ke jumlah kelas
              yang bisa Anda buka.
            </p>
          </div>
        </div>

        <div class="regroup-form">

          <label for="n-input" class="regroup-label">
            Jumlah kelas yang tersedia:
          </label>

          <input
            id="n-input"
            v-model.number="targetN"
            type="number"
            :min="2"
            :max="originalClusterCount"
            class="regroup-input"
            placeholder="Misal: 8"
          />

          <button
            @click="runRegrouping"
            class="btn-run"
            :disabled="isRegrouping || !targetN"
          >
            {{ isRegrouping ? '⏳ Membagi...' : '✂️ Bagi Sekarang' }}
          </button>

          <button
            v-if="isShowingRegrouped"
            @click="resetToOriginal"
            class="btn-secondary"
          >
            ↩️ Kembali ke {{ originalClusterCount }} Kelompok Asli
          </button>

        </div>

        <div v-if="regroupMessage" class="regroup-message" :class="regroupMessageClass">
          {{ regroupMessage }}
        </div>

      </div>

      <!-- ================= VISUALISASI ================= -->
      <div v-if="showVisualization" class="visualization-area">

        <h4>📊 Hasil Pembagian Kelas</h4>

        <!-- ❗ BELUM ANALISIS -->
        <div v-if="!analysisResult">
          <p class="empty-chart-state">⚠️ Clustering belum dijalankan</p>
        </div>

        <!-- ✅ SUDAH ANALISIS -->
        <div v-else class="visualization-stack">

                  <!-- CHART CARD -->
          <div class="viz-card chart-card">

            <div class="chart-layout">

              <!-- CHART -->
              <div class="chart-wrap">

                <div
                  v-if="chartDataPie.labels.length"
                  class="chart-canvas"
                >
                  <Doughnut
                    :data="chartDataPie"
                    :options="chartOptionsPie"
                  />
                </div>

                <p class="chart-total">
                  Total siswa:
                  {{ analysisResult?.summary?.total_siswa || 0 }}
                </p>

              </div>

              <!-- LEGEND -->
              <div class="custom-legend">

                <div
                  v-for="(label, index) in chartDataPie.labels"
                  :key="index"
                  class="legend-item"
                >

                  <span
                    class="legend-color"
                    :style="{
                      backgroundColor:
                      chartDataPie.datasets[0].backgroundColor[index]
                    }"
                  ></span>

                  <span>
                    {{ label }}
                  </span>

                </div>

              </div>

            </div>

          </div>

          <!-- ================= CLUSTER TAG ================= -->
          <div class="viz-card">

            <h5>🏷️ Identitas Tiap Kelas</h5>

            <table class="data-table">

              <thead>
                <tr>
                  <th>Kelas</th>
                  <th>Identitas Gaya Belajar</th>
                </tr>
              </thead>

              <tbody>

                <tr
                  v-for="item in analysisResult.clusters"
                  :key="item.cluster"
                >

                  <td>
                    <strong>
                      Kelas {{ item.cluster }}
                    </strong>
                  </td>

                  <td>
                    {{ item.label }}
                  </td> 

                </tr>

              </tbody>

            </table>

          </div>

          <!-- ================= KARAKTERISTIK KELAS ================= -->
          <div class="viz-card">

            <h5>📘 Karakteristik & Rekomendasi Tiap Kelas</h5>

            <table class="data-table">

              <thead>
                <tr>
                  <th>Kelas</th>
                  <th>Karakteristik</th>
                  <th>Rekomendasi</th>
                </tr>
              </thead>

              <tbody>

                <tr
                  v-for="item in analysisResult.clusters"
                  :key="'detail-' + item.cluster"
                >

                  <td>
                    <strong>
                      Kelas {{ item.cluster }}
                    </strong>
                  </td>

                  <td>
                    {{ item.interpretasi }}
                  </td>

                  <td>
                    {{ item.rekomendasi }}
                  </td>

                </tr>

              </tbody>

            </table>

          </div>

          <!-- ================= TABLE CARD ================= -->
          <div class="viz-card">
            <div class="table-header">

            <h5>👥 Daftar Siswa per Kelas</h5>

            <select v-model="selectedClass" class="class-filter">

              <option value="Semua">
                Semua Kelas
              </option>

              <option 
                v-for="kelas in availableClasses"
                :key="kelas"
                :value="kelas"
              >
                Kelas {{ kelas }}
              </option>

            </select>

          </div>

            <table class="data-table">
              <thead>
                <tr>
                  <th>Nama</th>
                  <th>Kelas</th>
                </tr>
              </thead>

              <tbody>
                <tr v-if="!analysisResult?.students?.length">
                  <td colspan="2" class="text-center">
                    Belum ada hasil clustering.
                  </td>
                </tr>
              
                <tr
                  v-for="(siswa, i) in filteredStudents"
                  :key="siswa.user_id || i"
                >
                  <td>{{ siswa.nama }}</td>
                  <td>
                    Kelas {{ siswa.cluster }}
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

        </div>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, onMounted, computed, watch } from 'vue'
import axios from 'axios'
import { Chart as ChartJS, ArcElement, Tooltip, Legend } from 'chart.js'
import { Doughnut } from 'vue-chartjs'

ChartJS.register(ArcElement, Tooltip, Legend)

const selectedClass = ref('Semua')

const availableClasses = computed(() => {

  if (!analysisResult.value?.clusters) return []

  return analysisResult.value.clusters.map(
    item => item.cluster
  )

})

const filteredStudents = computed(() => {

  if (
    selectedClass.value === 'Semua'
  ) {
    return analysisResult.value?.students || []
  }

  return analysisResult.value?.students.filter(
    siswa =>
      siswa.cluster == selectedClass.value
  )

})

const pieColors = ['#667eea', '#00bfa6', '#ff8a65', '#f06292', '#4db6ac', '#ffd54f']

/* =========================
   BAGIAN 1 — DATA SISWA
========================= */
const studentData = ref([])
const loading = ref(false)
const totalSiswa = computed(() => studentData.value.length)
const showVisualization = ref(false)
const chartDataPie = ref({ labels: [], datasets: [] })
const chartOptionsPie = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      display: false
    },
    tooltip: {
      callbacks: {
        label(context) {
          const label = context.label || ''
          const value = context.raw ?? 0
          return `${label}: ${value} siswa`
        }
      }
    }
  }
}

const fetchData = async () => {
  loading.value = true
  try {
    const token = localStorage.getItem('userToken')

    const response = await axios.get(
      `${import.meta.env.VITE_API_URL}/api/v1/tutor/students/`,
      { headers: { Authorization: `Token ${token}` } }
    )

    studentData.value = response.data

  } catch (error) {
    console.error("Gagal ambil data:", error)
  } finally {
    loading.value = false
  }
}

const formatDate = (dateString) => {
  if (!dateString) return "-"
  const date = new Date(dateString)
  return date.toLocaleDateString('id-ID', {
    day: 'numeric',
    month: 'short',
    year: 'numeric'
  })
}

/* =========================
   BAGIAN 2 — ML SESSION SYSTEM
========================= */

const currentTab = ref('Overview')
const isAnalyzing = ref(false)
const analysisResult = ref(null)

/* =========================
   REGROUPING STATE
========================= */
const isRegrouping        = ref(false)
const targetN             = ref(null)
const regroupMessage      = ref('')
const regroupMessageClass = ref('')
const originalAnalysis    = ref(null)   // simpan cluster asli sebelum regrouping
const isShowingRegrouped  = ref(false)

/* Jumlah cluster natural dari analisis utama */
const originalClusterCount = computed(() => {

  const src = originalAnalysis.value || analysisResult.value

  if (!src?.clusters) return 22

  // exclude noise
  const valid = src.clusters.filter(c => c.cluster !== -1)
  return valid.length
})

/* Jalankan regrouping */
const runRegrouping = async () => {

  if (!targetN.value || targetN.value < 2) {
    regroupMessage.value      = 'Masukkan jumlah kelas minimal 2.'
    regroupMessageClass.value = 'msg-error'
    return
  }

  isRegrouping.value        = true
  regroupMessage.value      = ''
  regroupMessageClass.value = ''

  try {

    const token = localStorage.getItem('userToken')

    const res = await axios.post(
      `${import.meta.env.VITE_API_URL}/api/v1/tutor/regroup/`,
      { n_clusters: targetN.value },
      { headers: { Authorization: `Token ${token}` } }
    )

    if (res.data.status === 'success') {

      // Simpan cluster asli kalau belum
      if (!originalAnalysis.value) {
        originalAnalysis.value = JSON.parse(
          JSON.stringify(analysisResult.value)
        )
      }

      // Ganti tampilan dashboard dengan hasil regrouping
      analysisResult.value = {
        summary : res.data.summary,
        clusters: res.data.clusters,
        students: res.data.students,
      }

      isShowingRegrouped.value  = true
      regroupMessage.value      = res.data.message
      regroupMessageClass.value = 'msg-success'

    } else {
      regroupMessage.value      = res.data.message || 'Regrouping gagal.'
      regroupMessageClass.value = 'msg-error'
    }

  } catch (error) {
    console.error('Regrouping error:', error)

    if (error.response?.data?.message) {
      regroupMessage.value = error.response.data.message
    } else {
      regroupMessage.value = 'Gagal terhubung ke server.'
    }

    regroupMessageClass.value = 'msg-error'
  } finally {
    isRegrouping.value = false
  }
}

/* Kembali ke cluster asli */
const resetToOriginal = () => {

  if (originalAnalysis.value) {
    analysisResult.value = JSON.parse(
      JSON.stringify(originalAnalysis.value)
    )
    isShowingRegrouped.value  = false
    targetN.value             = null
    regroupMessage.value      = ''
    regroupMessageClass.value = ''
  }
}

const sessionId = computed(() => {

  return (
    analysisResult.value?.summary?.session_id ||
    analysisResult.value?.session_id ||
    null
  )

})

const syncPieChartData = () => {

  if (!analysisResult.value?.clusters) return

  const clusters = analysisResult.value.clusters

  chartDataPie.value = {

    labels: clusters.map(
      c => `Kelas ${c.cluster}`
    ),

    datasets: [
      {
        data: clusters.map(
          c => c.jumlah_siswa
        ),

        backgroundColor: clusters.map(
          (_, i) => pieColors[i % pieColors.length]
        ),

        borderColor: '#fff',

        borderWidth: 2
      }
    ]
  }
}

watch(analysisResult, () => {

  syncPieChartData()

}, { immediate: true })

/* Ambil session clustering aktif dari backend */
const fetchLatestAnalysis = async () => {

  const token = localStorage.getItem('userToken')

  try {

    const res = await axios.get(
      `${import.meta.env.VITE_API_URL}/api/v1/tutor/latest-analysis/`,
      {
        headers: {
          Authorization: `Token ${token}`
        }
      }
    )

    analysisResult.value = res.data

    console.log(
      "SESSION ID FINAL:",
      analysisResult.value.summary.session_id
    )

    console.log("FULL RESPONSE:", res.data)

    console.log(
      "SESSION:",
      res.data?.summary?.session_id
    )

  } catch (e) {

  analysisResult.value = null

  console.log(
    "Belum ada session clustering"
  )

  }
}

/* Tutor klik Run Analysis */
const runAnalysis = async () => {

  isAnalyzing.value = true

  try {

    const token = localStorage.getItem('userToken')

    const response = await axios.post(
      `${import.meta.env.VITE_API_URL}/api/v1/tutor/run-analysis/`,
      {},
      { headers: { Authorization: `Token ${token}` } }
    )

    if (response.data.status === "not_ready") {
      alert(response.data.message)
      return
    }

    /* reload session terbaru */
    await fetchLatestAnalysis()

  } catch (error) {

    console.error("Gagal analisis:", error)

  if (error.response && error.response.data.message) {

    alert("Gagal: " + error.response.data.message)

  } else {

    alert("Terjadi kesalahan koneksi")

  }

  } finally {

    isAnalyzing.value = false

  }
}

/* lifecycle */
onMounted(() => {
  fetchData()
  fetchLatestAnalysis()
})
</script>

<style scoped>
/* =========================
   REGROUPING PANEL
========================= */
.regroup-panel {
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 20px 24px;
  margin: 16px 0 24px;
}

.regroup-header {
  margin-bottom: 16px;
}

.regroup-text h4 {
  font-size: 1.05rem;
  margin: 0 0 4px 0;
  color: #1a202c;
}

.regroup-text p {
  font-size: 0.9rem;
  color: #4a5568;
  margin: 0;
  line-height: 1.5;
}

.regroup-form {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.regroup-label {
  font-size: 0.9rem;
  color: #2d3748;
  font-weight: 500;
}

.regroup-input {
  padding: 8px 14px;
  border: 1px solid #cbd5e0;
  border-radius: 8px;
  font-size: 0.95rem;
  width: 100px;
  transition: border-color 0.2s;
}

.regroup-input:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.15);
}

.regroup-message {
  margin-top: 14px;
  padding: 10px 14px;
  border-radius: 8px;
  font-size: 0.9rem;
  line-height: 1.5;
}

.msg-success {
  background: #f0fff4;
  color: #22543d;
  border: 1px solid #9ae6b4;
}

.msg-error {
  background: #fff5f5;
  color: #742a2a;
  border: 1px solid #feb2b2;
}

.visualization-area {
  margin-top: 20px;
}

.viz-card {
  background: #fff;
  padding: 16px;
  border-radius: 10px;
  border: 1px solid #eee;
  margin-bottom: 16px;
}

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 12px;
  margin-bottom: 14px;
}

.chart-header h5 {
  margin: 0;
  font-size: 1rem;
}

.chart-subtitle {
  font-size: 0.85rem;
  color: #6b7280;
}

.chart-wrap {
  position: relative;
  height: 320px;
}

.empty-chart-state {
  margin: 0;
  color: #6b7280;
  font-style: italic;
}

/* ===== Layout ===== */
.dashboard-container {
  padding-top: 30px;
  padding-bottom: 50px;
}

/* ===== Header ===== */
.dashboard-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
}

.dashboard-header h1 {
  margin: 0;
  color: var(--text-dark);
  font-size: 1.8rem;
}

.dashboard-header p {
  color: #777;
  margin: 5px 0 0;
}

/* Profile */
.user-profile {
  display: flex;
  align-items: center;
  gap: 12px;
  background: white;
  padding: 10px 18px;
  border-radius: 50px;
  border: 1px solid #eee;
}

.avatar {
  font-size: 1.3rem;
  background: var(--background);
  width: 38px;
  height: 38px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
}

.info {
  display: flex;
  flex-direction: column;
}

.info .name {
  font-weight: bold;
  font-size: 0.9rem;
}

.info .role {
  font-size: 0.75rem;
  color: var(--primary);
}

/* ===== Tabs ===== */
.tabs {
  display: flex;
  gap: 10px;
  margin-bottom: 30px;
  border-bottom: 2px solid #eee;
  padding-bottom: 10px;
}

.tabs button {
  background: none;
  border: none;
  padding: 10px 18px;
  font-size: 0.95rem;
  font-weight: 600;
  color: #777;
  cursor: pointer;
  border-radius: 8px;
  transition: all 0.2s;
}

.tabs button:hover {
  background: var(--background);
  color: var(--primary);
}

.tabs button.active {
  background: var(--primary);
  color: white;
}

/* ===== Stats ===== */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
}

.stat-card {
  background: white;
  padding: 25px;
  border-radius: 14px;
  border: 1px solid #eee;
  box-shadow: 0 4px 12px rgba(0,0,0,0.04);
}

.stat-card h3 {
  margin: 0 0 10px;
  color: #777;
  font-size: 0.85rem;
  text-transform: uppercase;
}

.stat-card .number {
  font-size: 2.3rem;
  font-weight: 800;
  color: var(--primary);
  margin-bottom: 5px;
}

/* Status badge */
.status-badge {
  background: #fff9e6;
  color: #8a6d1f;
  padding: 6px 14px;
  border-radius: 20px;
  font-weight: bold;
  font-size: 0.85rem;
}

/* ===== Table Section ===== */
.card-box {
  background: white;
  border-radius: 14px;
  border: 1px solid #eee;
  overflow: hidden;
}

.box-header {
  padding: 20px;
  border-bottom: 1px solid #eee;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.box-header h3 {
  color: var(--text-dark);
  margin: 0;
}

/* Button kecil */
.btn-small {
  background: var(--background);
  border: none;
  padding: 8px 15px;
  border-radius: 8px;
  cursor: pointer;
  transition: 0.2s;
  font-weight: 600;
}

.btn-small:hover {
  background: #e5e7eb;
}

/* Table */
.table-responsive {
  overflow-x: auto;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
}

.data-table th,
.data-table td {
  padding: 14px 18px;
  text-align: left;
  border-bottom: 1px solid #eee;
}

.data-table th {
  background: #f9fafb;
  color: #666;
  font-weight: 600;
}

.text-center {
  text-align: center;
}

.empty-state {
  color: #aaa;
  font-style: italic;
  padding: 40px;
}

/* Status Done */
.status-done {
  background: #eef2ff;
  color: var(--primary-dark);
  padding: 5px 10px;
  border-radius: 15px;
  font-size: 0.8rem;
  font-weight: 600;
}

/* ===== ML Section ===== */
.control-panel {
  background: white;
  padding: 25px;
  border-radius: 14px;
  border: 1px solid #eee;
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 25px;
}

/* Button Run */
.btn-run {
  background: var(--primary);
  color: white;
  border: none;
  padding: 12px 25px;
  border-radius: 50px;
  font-weight: bold;
  cursor: pointer;
  transition: 0.2s;
}

.btn-run:hover {
  background: var(--primary-dark);
}

.btn-run:disabled {
  opacity: 0.7;
}

/* Secondary */
.actions {
  display: flex;
  gap: 12px;
  align-items: center;
}

.btn-secondary {
  background: var(--primary-dark);
  color: white;
  text-decoration: none;
  padding: 12px 25px;
  border-radius: 50px;
  font-weight: bold;
  display: inline-flex;
  align-items: center;
}

.btn-secondary:hover {
  opacity: 0.9;
}

/* Alert Success */
.alert-success {
  background: #eef2ff;
  color: var(--primary-dark);
  padding: 15px;
  border-radius: 10px;
  margin-bottom: 25px;
  border: 1px solid #c7d2fe;
}

.result-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 20px;
  border-radius: 12px;
  text-align: center;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.15);
}

.result-card h5 {
  margin: 0 0 12px;
  font-size: 0.85rem;
  font-weight: 600;
  opacity: 0.95;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.guide-card {
  background: white;
  border: 1px solid #eee;
  border-radius: 14px;
  padding: 24px;
  margin-top: 28px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.04);
}

.guide-header {
  margin-bottom: 20px;
}

.guide-header h3 {
  margin: 0 0 8px;
  color: var(--text-dark);
}

.guide-header p {
  margin: 0;
  color: #777;
  font-size: 0.95rem;
  line-height: 1.5;
}

.result-value {
  font-size: 1.8rem;
  font-weight: 800;
  letter-spacing: -0.5px;
}

.result-card.students-count {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  box-shadow: 0 4px 12px rgba(79, 172, 254, 0.15);
}

.result-card.clusters-count {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
  box-shadow: 0 4px 12px rgba(67, 233, 123, 0.15);
}

/* Animation */
.fade-in {
  animation: fadeIn 0.3s ease-out;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

/* ===================================================== */
/* =============== RESPONSIVE TAMBAHAN ================== */
/* ===================================================== */

/* ===== Tablet (<= 768px) ===== */
@media (max-width: 768px) {

  .dashboard-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 15px;
  }

  .dashboard-header h1 {
    font-size: 1.5rem;
  }

  .dashboard-header p {
    font-size: 0.9rem;
  }

  .user-profile {
    padding: 8px 14px;
  }

  .tabs {
    flex-wrap: wrap;
    gap: 8px;
  }

  .tabs button {
    padding: 8px 14px;
    font-size: 0.85rem;
  }

  .stats-grid {
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  }

  .stat-card {
    padding: 20px;
  }

  .stat-card .number {
    font-size: 1.8rem;
  }

  .box-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }

  .control-panel {
    flex-direction: column;
    align-items: flex-start;
    gap: 15px;
  }

  .actions {
    width: 100%;
    flex-wrap: wrap;
  }

  .btn-run,
  .btn-secondary {
    padding: 10px 18px;
    font-size: 0.9rem;
  }

  .model-results {
    grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
    gap: 15px;
  }

  .result-value {
    font-size: 1.4rem;
  }
}


/* ===== Mobile (<= 480px) ===== */
@media (max-width: 480px) {

  .dashboard-container {
    padding: 20px 10px;
  }

  .dashboard-header h1 {
    font-size: 1.3rem;
  }

  .dashboard-header p {
    font-size: 0.85rem;
  }

  .user-profile {
    width: 100%;
    justify-content: flex-start;
  }

  .tabs {
    flex-direction: column;
    gap: 6px;
  }

  .tabs button {
    width: 100%;
    text-align: center;
  }

  .stat-card {
    padding: 18px;
  }

  .stat-card .number {
    font-size: 1.6rem;
  }

  .btn-small {
    font-size: 0.8rem;
    padding: 6px 10px;
  }

  .data-table th,
  .data-table td {
    font-size: 0.8rem;
    padding: 8px;
  }

  .text-center {
    font-size: 0.85rem;
  }

  .control-panel {
    padding: 20px;
  }

  .btn-run {
    width: 100%;
    text-align: center;
  }

  .btn-secondary {
    width: 100%;
    justify-content: center;
  }

  .actions {
    flex-direction: column;
    width: 100%;
  }

  .model-results {
    grid-template-columns: 1fr;
    gap: 12px;
  }

  .result-card h5 {
    font-size: 0.8rem;
    margin-bottom: 10px;
  }

  .result-value {
    font-size: 1.3rem;
  }
}


/* ===== Mobile Kecil (<= 360px) ===== */
@media (max-width: 360px) {

  .dashboard-header h1 {
    font-size: 1.1rem;
  }

  .dashboard-header p {
    font-size: 0.75rem;
  }

  .tabs button {
    font-size: 0.75rem;
    padding: 8px;
  }

  .btn-run,
  .btn-secondary {
    font-size: 0.8rem;
    padding: 8px;
  }

  .stat-card .number {
    font-size: 1.4rem;
  }
}

.visualization-stack {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.chart-card {
  width: 100%;
}

.chart-layout {
  display: grid;
  grid-template-columns: 420px 1fr;
  gap: 40px;
  align-items: center;
}

.chart-wrap {
  width: 100%;
  max-width: 420px;
  margin: 0 auto;
}

.chart-canvas {
  height: 320px;
}

.custom-legend {
  flex: 1;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
  gap: 12px;
}

.custom-legend {
  align-content: start;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 0.95rem;
  color: #444;
}

.legend-color {
  width: 16px;
  height: 16px;
  border-radius: 4px;
}

.viz-card {
  transition: 0.2s ease;
}

.viz-card:hover {
  transform: translateY(-2px);
}

.status-badge {
  display: inline-block;
}

.viz-card .data-table {
  width: 100%;
  min-width: 600px;
}

.chart-wrap {
  max-width: 500px;
  margin: 0 auto;
}

.viz-card {
  overflow-x: auto;
}

.viz-card {
  height: 100%;
}

.chart-total {
  text-align: center;
  margin-top: 12px;
  font-size: 0.9rem;
  color: #6b7280;
}

.analysis-loading {
  background: white;
  border: 1px solid #eee;
  border-radius: 12px;
  padding: 30px;
  text-align: center;
  margin-bottom: 20px;
}

.loader {
  width: 40px;
  height: 40px;
  border: 4px solid #eee;
  border-top: 4px solid #667eea;
  border-radius: 50%;
  margin: 0 auto 15px;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.table-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  gap: 12px;
}

.class-filter {
  padding: 10px 14px;
  border-radius: 8px;
  border: 1px solid #ddd;
  background: white;
  font-size: 0.9rem;
  cursor: pointer;
}

@media (max-width: 768px) {

  .table-header {
    flex-direction: column;
    align-items: flex-start;
  }

  .class-filter {
    width: 100%;
  }

}

@media (max-width: 900px) {

  .chart-layout {
    grid-template-columns: 1fr;
  }

  .custom-legend {
    grid-template-columns: repeat(2, 1fr);
  }

}

</style>