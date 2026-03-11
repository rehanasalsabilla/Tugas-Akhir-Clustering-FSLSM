<template>
  <div class="analysis-container container">
    
    <div class="header-section">
      <div class="title-box">
        <h1>📊 Visualisasi Analisis</h1>
        <p>Dashboard performa model & Komposisi Gaya Belajar Siswa.</p>
      </div>
      <button @click="runAnalysis" class="btn-run" :disabled="isAnalyzing">
        {{ isAnalyzing ? '⏳ Sedang Menganalisis...' : '🔄 Update Analisis' }}
      </button>
    </div>

    <div v-if="!analysisDone && !isAnalyzing" class="empty-state">
      <div class="icon">📈</div>
      <h3>Data Belum Tersedia</h3>
      <p>Klik tombol update untuk menjalankan Machine Learning.</p>
    </div>

    <div v-if="isAnalyzing" class="loading-state">
      <div class="spinner"></div>
      <p>Sedang menghitung Silhouette, DBI, & Komposisi Kelas...</p>
    </div>

    <div v-if="analysisDone" class="charts-area fade-in">
      
      <div class="recommendation-card">
        <span class="emoji">💡</span>
        <div class="text">
          <strong>Insight AI:</strong>
          <p>{{ recommendationText }}</p>
        </div>
      </div>

      <div class="composition-section">
        <h2 class="section-title">🏫 Komposisi Gaya Belajar Siswa</h2>
        <div class="composition-grid">
          
          <div class="chart-pie-card">
            <div class="canvas-wrapper-pie">
              <Doughnut :data="chartDataPie" :options="chartOptionsPie" />
            </div>
          </div>

          <div class="stats-list">
            <div v-for="(stat, idx) in classStats" :key="idx" class="stat-item">
              <div class="color-dot" :style="{ background: pieColors[idx] }"></div>
              <div class="stat-info">
                <span class="label">{{ stat.label }}</span>
                <span class="value">{{ stat.jumlah }} Siswa ({{ stat.persen }}%)</span>
                <div class="progress-bar">
                  <div class="fill" :style="{ width: stat.persen + '%', background: pieColors[idx] }"></div>
                </div>
              </div>
            </div>
          </div>

        </div>
      </div>

      <h2 class="section-title" style="margin-top: 40px;">📉 Evaluasi Algoritma</h2>
      <div class="charts-grid">
        <div class="chart-card">
          <h3>🏆 Silhouette Score (Higher is Better)</h3>
          <div class="canvas-wrapper">
            <Bar :data="chartDataSilhouette" :options="chartOptions" />
          </div>
        </div>
        <div class="chart-card">
          <h3>📉 Davies-Bouldin (Lower is Better)</h3>
          <div class="canvas-wrapper">
            <Bar :data="chartDataDBI" :options="chartOptions" />
          </div>
        </div>
        <div class="chart-card">
          <h3>📊 Calinski-Harabasz (Higher is Better)</h3>
          <div class="canvas-wrapper">
            <Bar :data="chartDataCH" :options="chartOptions" />
          </div>
        </div>
      </div>

      <div class="student-cluster-section">
        <h2 class="section-title">👥 Daftar Pembagian Kelompok</h2>
        <div class="table-responsive">
          <table class="cluster-table">
            <thead>
              <tr>
                <th>Nama Siswa</th>
                <th>Kategori</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(siswa, index) in studentClusterList" :key="index">
                <td><strong>{{ siswa.nama }}</strong></td>
                <td><span class="badge-cluster" :class="'c-'+siswa.cluster">{{ siswa.kategori }}</span></td>
                <td>✅ Terklasifikasi</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import axios from 'axios';
import { Chart as ChartJS, Title, Tooltip, Legend, BarElement, ArcElement, CategoryScale, LinearScale } from 'chart.js';
import { Bar, Doughnut } from 'vue-chartjs';

// Registrasi Komponen Chart
ChartJS.register(CategoryScale, LinearScale, BarElement, ArcElement, Title, Tooltip, Legend);

const isAnalyzing = ref(false);
const analysisDone = ref(false);
const recommendationText = ref('');
const studentClusterList = ref([]);
const classStats = ref([]); // Data Persentase

// Warna Tema
const pieColors = ['#6C63FF', '#00BFA6', '#FF6B6B']; // Ungu, Hijau, Merah

// Data Grafik
const chartDataSilhouette = ref({ labels: [], datasets: [] });
const chartDataDBI = ref({ labels: [], datasets: [] });
const chartDataCH = ref({ labels: [], datasets: [] });
const chartDataPie = ref({ labels: [], datasets: [] });

// Opsi Grafik
const chartOptions = { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } } };
const chartOptionsPie = { responsive: true, maintainAspectRatio: false, plugins: { legend: { position: 'bottom' } } };

// --- LOGIC LOAD DATA (PERSISTENCE) ---
const loadFromStorage = () => {
  const savedData = localStorage.getItem('hasil_analisis_tersimpan')

  if (!savedData) return

  try {
    const parsed = JSON.parse(savedData)

    if (!parsed.kmeans) {
      console.warn("Data lama tidak valid")
      return
    }

    applyDataToUI(parsed)

  } catch (err) {
    console.error("LocalStorage rusak", err)
  }
}

const applyDataToUI = (hasil) => {

  // 🔒 PROTEKSI DATA
  if (!hasil || !hasil.kmeans) {
    console.warn("Data ML belum tersedia")
    return
  }

  recommendationText.value = hasil.rekomendasi || ''
  studentClusterList.value = hasil.detail_siswa || []
  classStats.value = hasil.komposisi_kelas || []

  const labels = ['K-Means', 'Fuzzy C-Means', 'HDBSCAN']
  const barColors = ['#6C63FF', '#00BFA6', '#FF6B6B']

  chartDataSilhouette.value = {
    labels,
    datasets: [{
      label: 'Score',
      backgroundColor: barColors,
      data: [
        hasil.kmeans?.silhouette ?? 0,
        hasil.fcm?.silhouette ?? 0,
        hasil.hdbscan?.silhouette ?? 0
      ],
      borderRadius: 5
    }]
  }

  chartDataDBI.value = {
    labels,
    datasets: [{
      label: 'Index',
      backgroundColor: barColors,
      data: [
        hasil.kmeans?.dbi ?? 0,
        hasil.fcm?.dbi ?? 0,
        hasil.hdbscan?.dbi ?? 0
      ],
      borderRadius: 5
    }]
  }

  chartDataCH.value = {
    labels,
    datasets: [{
      label: 'Score',
      backgroundColor: barColors,
      data: [
        hasil.kmeans?.ch ?? 0,
        hasil.fcm?.ch ?? 0,
        hasil.hdbscan?.ch ?? 0
      ],
      borderRadius: 5
    }]
  }

  if (hasil.komposisi_kelas) {
    chartDataPie.value = {
      labels: hasil.komposisi_kelas.map(item => item.label),
      datasets: [{
        backgroundColor: pieColors,
        data: hasil.komposisi_kelas.map(item => item.jumlah),
        borderWidth: 0
      }]
    }
  }

  analysisDone.value = true
}

const runAnalysis = async () => {
  isAnalyzing.value = true

  try {
    const token = localStorage.getItem('userToken')

    const response = await axios.post(
      `${import.meta.env.VITE_API_URL}/api/v1/run-analysis/`,
      {},
      { headers: { Authorization: `Token ${token}` } }
    )

    if (response.data.status === "not_ready") {
      alert("ML pipeline belum tersedia")
      return
    }

    localStorage.setItem(
      'hasil_analisis_tersimpan',
      JSON.stringify(response.data)
    )

    applyDataToUI(response.data)

  } catch (error) {
    console.error("Gagal:", error)
    alert("Gagal analisis. Pastikan backend jalan.")
  } finally {
    isAnalyzing.value = false
  }
}

const fetchLatestAnalysis = async () => {

  const token = localStorage.getItem('userToken')

  try {

    const res = await axios.get(
      `${import.meta.env.VITE_API_URL}/api/v1/latest-analysis/`,
      { headers: { Authorization: `Token ${token}` } }
    )

    applyDataToUI(res.data)

  } catch (e) {

    console.log("Belum ada analisis")

  }
}

onMounted(() => {
  fetchLatestAnalysis();
});
</script>

<style scoped>
.analysis-container { padding: 40px 20px; max-width: 1200px; margin: 0 auto; }
.header-section { display: flex; justify-content: space-between; align-items: center; margin-bottom: 30px; border-bottom: 2px solid #eee; padding-bottom: 20px; }
.title-box h1 { margin: 0; color: #2C3E50; font-size: 1.8rem; }
.btn-run { background: #2C3E50; color: white; border: none; padding: 12px 25px; border-radius: 8px; font-weight: bold; cursor: pointer; }

/* LAYOUT SECTION */
.section-title { font-size: 1.2rem; margin-bottom: 20px; color: #2C3E50; border-left: 5px solid #6C63FF; padding-left: 15px; }
.composition-section { background: white; padding: 30px; border-radius: 15px; border: 1px solid #eee; box-shadow: 0 5px 20px rgba(0,0,0,0.05); }

/* PIE CHART GRID */
.composition-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 40px; align-items: center; }
.canvas-wrapper-pie { height: 250px; position: relative; }

/* STATS LIST */
.stat-item { display: flex; gap: 15px; margin-bottom: 15px; align-items: center; }
.color-dot { width: 12px; height: 12px; border-radius: 50%; margin-top: 5px; }
.stat-info { flex: 1; }
.stat-info .label { display: block; font-weight: bold; font-size: 0.9rem; color: #555; }
.stat-info .value { font-size: 0.85rem; color: #888; margin-bottom: 5px; display: block; }
.progress-bar { height: 6px; background: #eee; border-radius: 10px; overflow: hidden; }
.fill { height: 100%; border-radius: 10px; }

/* BAR CHARTS */
.charts-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin-bottom: 40px; }
.chart-card { background: white; padding: 20px; border-radius: 15px; border: 1px solid #eee; box-shadow: 0 5px 15px rgba(0,0,0,0.03); }
.chart-card h3 { text-align: center; font-size: 0.9rem; margin-bottom: 15px; color: #555; }
.canvas-wrapper { height: 200px; }

/* TABLE */
.student-cluster-section { background: white; padding: 30px; border-radius: 15px; border: 1px solid #eee; margin-top: 40px; }
.cluster-table { width: 100%; border-collapse: collapse; }
.cluster-table th { background: #f8f9fa; padding: 12px; text-align: left; }
.cluster-table td { padding: 12px; border-bottom: 1px solid #eee; }
.badge-cluster { padding: 5px 12px; border-radius: 50px; font-weight: bold; font-size: 0.8rem; }
.c-0 { background: #e0e7ff; color: #6C63FF; }
.c-1 { background: #d1fae5; color: #00BFA6; }
.c-2 { background: #fee2e2; color: #FF6B6B; }

/* STATES */
.empty-state, .loading-state { text-align: center; padding: 50px; background: #f9f9f9; border-radius: 15px; }
.recommendation-card { background: #e0f2fe; border: 1px solid #bae6fd; color: #0369a1; padding: 15px; border-radius: 10px; margin-bottom: 30px; display: flex; gap: 10px; }

/* RESPONSIVE */
@media (max-width: 768px) {
  .composition-grid { grid-template-columns: 1fr; }
}
</style>