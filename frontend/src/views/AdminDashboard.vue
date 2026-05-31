<template>
  <div class="dashboard-container container">
    
    <!-- HEADER -->
    <div class="dashboard-header">
      <div class="header-text">
        <h1>👋 Dashboard Admin</h1>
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
        v-for="tab in ['Overview', 'Data Siswa', 'Analisis Gaya Belajar']" 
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

        <div class="stat-card teal">
          <h3>Total Algoritma</h3>

          <div class="number">
            8
          </div>

          <small>
            Algoritma clustering tersedia
          </small>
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
                  Suka belajar melalui praktik, diskusi, dan aktivitas langsung.
                </td>
              </tr>

              <tr>
                <td>Processing</td>
                <td><strong>Reflective</strong></td>
                <td>
                  Cenderung memahami materi melalui refleksi dan pemikiran mandiri.
                </td>
              </tr>

              <tr>
                <td>Perception</td>
                <td><strong>Sensing</strong></td>
                <td>
                  Menyukai fakta konkret, contoh nyata, dan pembelajaran praktis.
                </td>
              </tr>

              <tr>
                <td>Perception</td>
                <td><strong>Intuitive</strong></td>
                <td>
                  Menyukai konsep, teori, inovasi, dan eksplorasi ide baru.
                </td>
              </tr>

              <tr>
                <td>Input</td>
                <td><strong>Visual</strong></td>
                <td>
                  Lebih mudah memahami gambar, diagram, video, dan ilustrasi.
                </td>
              </tr>

              <tr>
                <td>Input</td>
                <td><strong>Verbal</strong></td>
                <td>
                  Lebih nyaman belajar melalui teks, membaca, dan penjelasan verbal.
                </td>
              </tr>

              <tr>
                <td>Understanding</td>
                <td><strong>Sequential</strong></td>
                <td>
                  Memahami materi secara bertahap dan terstruktur step-by-step.
                </td>
              </tr>

              <tr>
                <td>Understanding</td>
                <td><strong>Global</strong></td>
                <td>
                  Cenderung memahami gambaran besar terlebih dahulu sebelum detail.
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
    <div v-if="currentTab === 'Analisis Gaya Belajar'" class="tab-content fade-in">
      
      <!-- CONTROL -->
      <div class="control-panel">
        <div class="text">
          <h3>📊 Analisis Gaya Belajar</h3>
          <p>Klik tombol untuk menjalankan analisis kelompok gaya belajar siswa secara otomatis.</p>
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

      <!-- CONFIG -->
      <div class="analysis-config">

        <!-- LEFT -->
        <div class="config-card">

          <label class="config-label">
            Pilih Algoritma
          </label>

          <select
            v-model="selectedAlgorithm"
            class="algorithm-dropdown"
          >
            <option
              v-for="algo in algorithmOptions"
              :key="algo"
              :value="algo"
            >
              {{ algo }}
            </option>
          </select>

        </div>

        <!-- RIGHT -->
        <div class="config-card">

          <label class="config-label">
            Best Algorithm
          </label>

          <div class="best-model-placeholder">

            <template
              v-if="
                analysisResult?.summary?.best_model
              "
            >

              <strong>
                🏆 {{
                  analysisResult.summary.best_model
                }}
              </strong>

              <p>
                Model terbaik berdasarkan evaluasi clustering.
              </p>

            </template>

            <template v-else>

              <strong>
                Belum ada hasil compare
              </strong>

              <p>
                Jalankan mode COMPARE untuk melihat model terbaik.
              </p>

            </template>

          </div>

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

      <!-- ================= VISUALISASI ================= -->
      <div v-if="showVisualization" class="visualization-area">

        <h4>📊 Visualisasi Analisis</h4>

        <!-- ❗ BELUM ANALISIS -->
        <div v-if="!analysisResult">
          <p class="empty-chart-state">⚠️ Clustering belum dijalankan</p>
        </div>

        <!-- ✅ SUDAH ANALISIS -->
        <div v-else>

          <!-- ================= CHART CARD ================= -->
          <div class="viz-card chart-card-full">

            <div class="chart-layout">

              <!-- CHART -->
              <div class="chart-left">

                <div class="chart-header">
                  <h5>Komposisi Cluster</h5>    
                  <span class="chart-subtitle">
                    Distribusi siswa per cluster
                  </span>
                </div>

                <div
                  v-if="
                    chartDataPie.labels.length &&
                    chartDataPie.datasets.length
                  "
                  class="chart-wrap"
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
              <div class="chart-right">

                <div
                  v-for="(label, i) in chartDataPie.labels"
                  :key="i"
                  class="legend-item"
                >

                  <span
                    class="legend-color"
                    :style="{
                      backgroundColor:
                      chartDataPie.datasets?.[0]?.backgroundColor?.[i]
                    }"
                  ></span>

                  <span>{{ label }}</span>

                </div>

              </div>

            </div>

          </div>

          <!-- ================= EVALUATION CARD ================= -->
          <div class="viz-card">

            <div class="table-header">
              <h5>📈 Evaluasi Clustering</h5>
            </div>

            <table class="data-table">

              <thead>
                <tr>
                  <th>Metric</th>
                  <th>Nilai</th>
                  <th>Keterangan</th>
                </tr>
              </thead>

              <tbody>

                <tr>
                  <td>Silhouette Score</td>

                  <td>
                    {{
                      analysisResult?.evaluation?.silhouette ?? '-'
                    }}
                  </td>

                  <td>
                    Semakin mendekati 1 semakin baik
                  </td>
                </tr>

                <tr>
                  <td>Davies Bouldin Index</td>

                  <td>
                    {{
                      analysisResult?.evaluation?.dbi ?? '-'
                    }}
                  </td>

                  <td>
                    Semakin kecil semakin baik
                  </td>
                </tr>

                <tr>
                  <td>Calinski Harabasz Index</td>

                  <td>
                    {{
                      analysisResult?.evaluation?.chi ?? '-'
                    }}
                  </td>

                  <td>
                    Semakin besar semakin baik
                  </td>
                </tr>

              </tbody>

            </table>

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
                      {{
                        Number(item.cluster) === -1
                          ? 'Noise / Outlier'
                          : `Kelas ${item.cluster}`
                      }}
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
                      {{
                        Number(item.cluster) === -1
                          ? 'Noise / Outlier'
                          : `Kelas ${item.cluster}`
                      }}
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

              <h5>👥 Daftar Siswa per Cluster</h5>

              <select v-model="selectedCluster" class="cluster-dropdown">

                <option value="all">
                  Semua Cluster
                </option>

                <option
                  v-for="cluster in availableClusters"
                  :key="cluster"
                  :value="cluster"
                >
                  {{
                    Number(cluster) === -1
                    ? 'Noise / Outlier'
                    : `Cluster ${cluster}`
                  }}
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

                <template v-if="filteredStudents.length === 0">

                  <tr>
                    <td colspan="2"
                        style="padding:24px;text-align:center;color:grey;font-style:italic">
                      Tidak ada data. Jalankan analisis terlebih dahulu.
                    </td>
                  </tr>

                </template>

                <template v-else>

                  <tr
                    v-for="(siswa, i) in filteredStudents"
                    :key="siswa.user_id || i"
                  >
                    <td>{{ siswa.nama }}</td>

                    <td>
                      {{
                        Number(siswa.cluster) === -1
                          ? 'Noise/Outlier'
                          : `Cluster ${siswa.cluster}`
                      }}
                    </td>
                  </tr>

                </template>

              </tbody>

            </table>

          </div>

        </div>
      </div>

      <!-- ================= RESULT INFO ================= -->
      <div v-if="analysisResult" class="best-model-container">

        <h4>📊 Ringkasan Hasil Analisis </h4>

        <div class="model-results">

          <div class="result-card model-selected">
            <h5>Mode Analisis</h5>
            <div class="result-value">
              {{ selectedAlgorithm || '-' }}
            </div>
          </div>
          
          <div class="result-card students-count">
            <h5>Total Siswa</h5>
            <div class="result-value">{{ totalSiswa }}</div>
          </div>
          
          <div class="result-card clusters-count">
            <h5>Jumlah Cluster</h5>
            <div class="result-value">
              {{ analysisResult?.summary?.total_cluster || 0 }}
            </div>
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

const pieColors = [
  '#667eea',
  '#00bfa6',
  '#ff8a65',
  '#f06292',
  '#4db6ac',
  '#ffd54f',
  '#7e57c2',
  '#26a69a',
  '#ef5350',
  '#ab47bc',
  '#5c6bc0',
  '#29b6f6',
  '#66bb6a',
  '#ffa726',
  '#8d6e63',
  '#78909c',
  '#ec407a',
  '#42a5f5',
  '#9ccc65',
  '#ff7043'
]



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
      position: 'bottom'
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



const selectedCluster = ref('all')

const selectedAlgorithm = ref('COMPARE')

const algorithmOptions = [
  'COMPARE',
  'UMAP + HDBSCAN',
  'UMAP + KMEANS++',
  'UMAP + FCM',
  'UMAP + DBSCAN',

  'HDBSCAN',
  'KMEANS++',
  'FCM',
  'DBSCAN'
] 

const availableClusters = computed(() => {

  if (!analysisResult.value?.students) return []

  return [
    ...new Set(
      analysisResult.value.students.map(
        s => s.cluster
      )
    )
  ]
})

const filteredStudents = computed(() => {

  if (!analysisResult.value?.students) return []

  if (selectedCluster.value === 'all') {
    return analysisResult.value.students
  }

  return analysisResult.value.students.filter(
    s => String(s.cluster) === String(selectedCluster.value)
  )
})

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
   BAGIAN 2 — CLUSTERING ANALYSIS
========================= */

const currentTab = ref('Overview')
const isAnalyzing = ref(false)
const analysisResult = ref(null)

const syncPieChartData = () => {

  if (!analysisResult.value?.clusters) return

  const clusters = [...analysisResult.value.clusters].sort(
    (a, b) => Number(a.cluster) - Number(b.cluster)
  )

  chartDataPie.value = {

    labels: clusters.map(c => {

      if (Number(c.cluster) === -1) {
        return 'Noise / Outlier'
      }

      return `Cluster ${c.cluster}`

    }),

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

watch(analysisResult, (newVal) => {

  if (!newVal) return

  syncPieChartData()

}, { immediate: true })

/* Admin jalankan clustering */
const runAnalysis = async () => {
  analysisResult.value = null
  selectedCluster.value = 'all'
  chartDataPie.value = {
    labels: [],
    datasets: []
  }
  
  isAnalyzing.value = true

  try {

    const token = localStorage.getItem('userToken')

    const response = await axios.post(
      `${import.meta.env.VITE_API_URL}/api/v1/admin/run-analysis/`,
      {
        algorithm: selectedAlgorithm.value
      },
      {
        headers: {
          Authorization: `Token ${token}`
        }
      }
    )

    analysisResult.value = response.data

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
})
</script>

<style scoped>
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

/* Best Model Container */
.best-model-container {
  background: white;
  padding: 25px;
  border-radius: 14px;
  border: 1px solid #eee;
}

.best-model-container h4 {
  margin: 0 0 20px;
  color: var(--text-dark);
  font-size: 1.1rem;
}

.model-results {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 18px;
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

.result-value {
  font-size: 1.8rem;
  font-weight: 800;
  letter-spacing: -0.5px;
}

.result-card.model-selected {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  box-shadow: 0 4px 12px rgba(245, 87, 108, 0.15);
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

  .best-model-container {
    padding: 18px;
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
  min-width: 700px;
}

.viz-card {
  overflow-x: auto;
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

.chart-card-full {
  width: 100%;
  margin-bottom: 20px;
}

.chart-layout {
  display: grid;
  grid-template-columns: 1fr 320px;
  gap: 30px;
  align-items: center;
}

.chart-left {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.chart-right {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 14px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 0.95rem;
}

.legend-color {
  width: 16px;
  height: 16px;
  border-radius: 4px;
}

.table-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 18px;
}

.cluster-dropdown {
  padding: 10px 14px;
  border-radius: 10px;
  border: 1px solid #ddd;
  font-size: 0.9rem;
}

@media (max-width: 992px) {

  .chart-layout {
    grid-template-columns: 1fr;
  }

  .chart-right {
    grid-template-columns: repeat(2, 1fr);
  }

}

.algorithm-dropdown {
  padding: 12px 16px;
  border-radius: 12px;
  border: 1px solid #ddd;
  background: white;
  font-weight: 600;
  min-width: 220px;
  cursor: pointer;
  transition: 0.2s;
}

.algorithm-dropdown:focus {
  outline: none;
  border-color: #667eea;
}

.analysis-config {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
  margin-bottom: 25px;
}

.config-card {
  background: white;
  border: 1px solid #eee;
  border-radius: 14px;
  padding: 20px;
}

.config-label {
  display: block;
  font-weight: 700;
  margin-bottom: 12px;
  color: var(--text-dark);
}

.best-model-placeholder strong {
  display: block;
  margin-bottom: 8px;
  color: var(--primary);
}

.best-model-placeholder p {
  margin: 0;
  color: #777;
  line-height: 1.5;
}

@media (max-width: 768px) {

  .analysis-config {
    grid-template-columns: 1fr;
  }

}

</style>