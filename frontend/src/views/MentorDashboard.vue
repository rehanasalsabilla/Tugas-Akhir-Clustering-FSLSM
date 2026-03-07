<template>
  <div class="dashboard-container container">
    
    <div class="dashboard-header">
      <div class="header-text">
        <h1>👋 Dashboard Tutor</h1>
        <p>Kelola data siswa dan jalankan komparasi algoritma clustering.</p>
      </div>
      <div class="user-profile">
        <div class="avatar">👨‍🏫</div>
        <div class="info">
          <span class="name">Tutor Admin</span>
          <span class="role">Administrator</span>
        </div>
      </div>
    </div>

    <div class="tabs">
      <button 
        v-for="tab in ['Overview', 'Data Siswa', 'Eksperimen ML']" 
        :key="tab"
        :class="{ active: currentTab === tab }"
        @click="currentTab = tab"
      >
        {{ tab }}
      </button>
    </div>

    <div v-if="currentTab === 'Overview'" class="tab-content fade-in">
      <div class="stats-grid">
        <div class="stat-card purple">
          <h3>Total Siswa</h3>
          <div class="number">{{ totalSiswa }}</div>
          <small>Data responden masuk</small>
        </div>
        <div class="stat-card teal">
          <h3>Algoritma</h3>
          <div class="number">3</div>
          <small>K-Means, FCM, HDBSCAN</small>
        </div>
        <div class="stat-card orange">
          <h3>Status Model</h3>
          <span class="status-badge">Siap Training</span>
        </div>
      </div>
    </div>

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
                <td colspan="5" class="text-center">⏳ Sedang memuat data dari server...</td>
              </tr>
              
              <tr v-else-if="studentData.length === 0">
                <td colspan="5" class="text-center empty-state">Belum ada siswa yang mengisi kuesioner.</td>
              </tr>

              <tr v-else v-for="(item, index) in studentData" :key="item.id">
                <td>{{ index + 1 }}</td>
                <td>
                  <strong>{{ item.user.nama }}</strong>
                </td>
                <td>{{ item.user.email }}</td>
                <td>{{ formatDate(item.tanggal_isi) }}</td>
                <td>
                  <span class="status-done">✅ Sudah Isi</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <div v-if="currentTab === 'Eksperimen ML'" class="tab-content fade-in">
      
      <div class="control-panel">
        <div class="text">
          <h3>🔬 Komparasi Algoritma</h3>
          <p>Klik tombol untuk menjalankan analisis. Setelah itu, buka halaman visualisasi.</p>
        </div>

        <div class="actions">
          <button @click="runAnalysis" class="btn-run" :disabled="isAnalyzing">
            {{ isAnalyzing ? '⏳ Sedang Menganalisis...' : '▶ Jalankan Analisis' }}
          </button>

          <RouterLink to="/tutor/analisis" class="btn-secondary">
            📊 Visualisasi Analisis
          </RouterLink>
        </div>
      </div>

      <div v-if="analysisResult" class="results-area">
        <div class="alert-success">
          ✅ <strong>Analisis Selesai!</strong> {{ analysisResult.rekomendasi }}
        </div>
        
        <div class="research-table-container">
          <h4>📋 Tabel Evaluasi Model (Real-Time Result)</h4>
          <table class="comparison-table">
            <thead>
              <tr>
                <th>Algoritma</th>
                <th>Silhouette Score (Kualitas) ⬆</th>
                <th>Davies-Bouldin (Error) ⬇</th>
                <th>Waktu Eksekusi</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>K-Means</td>
                <td>{{ analysisResult?.kmeans?.silhouette ?? '-' }}</td>
                <td>{{ analysisResult?.kmeans?.dbi ?? '-' }}</td>
                <td>{{ analysisResult?.kmeans?.time ?? '-' }}</td>
              </tr>
              
              <tr>
                <td>Fuzzy C-Means</td>
                <td>{{ analysisResult?.fcm?.silhouette ?? '-' }}</td>
                <td>{{ analysisResult?.fcm?.dbi ?? '-' }}</td>
                <td>{{ analysisResult?.fcm?.time ?? '-' }}</td>
              </tr>

              <tr>
                <td>HDBSCAN</td>
                <td>{{ analysisResult?.hdbscan?.silhouette ?? '-' }}</td>
                <td>{{ analysisResult?.hdbscan?.dbi ?? '-' }}</td>
                <td>{{ analysisResult?.hdbscan?.time ?? '-' }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue';
import axios from 'axios';

// --- BAGIAN 1: LOGIKA DATA SISWA ---
const studentData = ref([]);
const loading = ref(false);
const totalSiswa = computed(() => studentData.value.length);

const fetchData = async () => {
  loading.value = true;
  try {
    const token = localStorage.getItem('userToken');
    const response = await axios.get(`${import.meta.env.VITE_API_URL}/api/v1/list-siswa/`, {
      headers: { Authorization: `Token ${token}` }
    });
    studentData.value = response.data;
  } catch (error) {
    console.error("Gagal ambil data:", error);
  } finally {
    loading.value = false;
  }
};

const formatDate = (dateString) => {
  if (!dateString) return "-";
  const date = new Date(dateString);
  return date.toLocaleDateString('id-ID', { day: 'numeric', month: 'short', year: 'numeric' });
};

// --- BAGIAN 2: LOGIKA MACHINE LEARNING (DENGAN PENYIMPANAN OTOMATIS) ---
const currentTab = ref('Overview'); 
const isAnalyzing = ref(false);
const analysisResult = ref(null); 

// FUNGSI 1: Ambil data dari "Laci" LocalStorage saat halaman dibuka
const loadAnalysisFromStorage = () => {
  // Kita pakai Kunci 'hasil_analisis_tersimpan' yang SAMA dengan halaman Analisis
  // Jadi kalau kamu update di Halaman Analisis, di Dashboard juga ikut terupdate! Keren kan?
  const savedData = localStorage.getItem('hasil_analisis_tersimpan');
  
  if (savedData) {
    try {
      analysisResult.value = JSON.parse(savedData);
    } catch (e) {
      console.error("Data storage rusak", e);
    }
  }
};

const runAnalysis = async () => {
  isAnalyzing.value = true;
  analysisResult.value = null; 

  try {
    const token = localStorage.getItem('userToken');
    
    // PANGGIL BACKEND
    const response = await axios.post(`${import.meta.env.VITE_API_URL}/api/v1/run-analysis/`, {}, {
      headers: { Authorization: `Token ${token}` }
    });

    // SIMPAN DATA KE VARIABEL
      if (response.data.status === "not_ready") {
      alert(response.data.message)
      return
    }

    analysisResult.value = response.data;

    // FUNGSI 2: SIMPAN KE LOCALSTORAGE (Supaya tidak hilang saat pindah page)
    localStorage.setItem('hasil_analisis_tersimpan', JSON.stringify(response.data));

    console.log("Hasil Analisis:", analysisResult.value);
    alert("Analisis Selesai! Data berhasil disimpan.");

  } catch (error) {
    console.error("Gagal analisis:", error);
    if (error.response && error.response.data.error) {
        alert("Gagal: " + error.response.data.error);
    } else {
        alert("Terjadi kesalahan koneksi ke server AI.");
    }
  } finally {
    isAnalyzing.value = false;
  }
};

// --- SAAT KOMPONEN DIPASANG (ON MOUNTED) ---
onMounted(() => {
  fetchData(); // Ambil data siswa
  loadAnalysisFromStorage(); // Cek apakah ada data analisis lama?
});
</script>

<style scoped>
/* CSS SAMA SEPERTI SEBELUMNYA */
.dashboard-container { padding-top: 30px; padding-bottom: 50px; }
.dashboard-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 30px; }
.dashboard-header h1 { margin: 0; color: #2C3E50; font-size: 1.8rem; }
.dashboard-header p { color: #888; margin: 5px 0 0; }
.user-profile { display: flex; align-items: center; gap: 15px; background: white; padding: 10px 20px; border-radius: 50px; border: 1px solid #eee; }
.avatar { font-size: 1.5rem; background: #f0f0ff; width: 40px; height: 40px; display: flex; align-items: center; justify-content: center; border-radius: 50%; }
.info { display: flex; flex-direction: column; }
.info .name { font-weight: bold; font-size: 0.9rem; }
.info .role { font-size: 0.75rem; color: #6C63FF; }

.tabs { display: flex; gap: 10px; margin-bottom: 30px; border-bottom: 2px solid #eee; padding-bottom: 10px; }
.tabs button { background: none; border: none; padding: 10px 20px; font-size: 1rem; font-weight: 600; color: #888; cursor: pointer; border-radius: 8px; transition: all 0.2s; }
.tabs button:hover { background: #f9f9f9; color: #6C63FF; }
.tabs button.active { background: #6C63FF; color: white; }

/* Stats Card */
.stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; }
.stat-card { background: white; padding: 25px; border-radius: 15px; border: 1px solid #eee; box-shadow: 0 4px 15px rgba(0,0,0,0.03); }
.stat-card h3 { margin: 0 0 10px; color: #888; font-size: 0.9rem; text-transform: uppercase; letter-spacing: 1px; }
.stat-card .number { font-size: 2.5rem; font-weight: 800; color: #2C3E50; margin-bottom: 5px; }
.stat-card.purple .number { color: #6C63FF; }
.stat-card.teal .number { color: #00BFA6; }
.status-badge { background: #fff3cd; color: #856404; padding: 5px 12px; border-radius: 20px; font-weight: bold; font-size: 0.85rem; }

/* Table */
.card-box { background: white; border-radius: 15px; border: 1px solid #eee; overflow: hidden; }
.box-header { padding: 20px; border-bottom: 1px solid #eee; display: flex; justify-content: space-between; align-items: center; }
.btn-small { background: #f0f0f0; border: none; padding: 8px 15px; border-radius: 5px; cursor: pointer; transition: 0.2s; }
.btn-small:hover { background: #e0e0e0; }

.table-responsive { overflow-x: auto; }
.data-table { width: 100%; border-collapse: collapse; }
.data-table th, .data-table td { padding: 15px 20px; text-align: left; border-bottom: 1px solid #eee; }
.data-table th { background: #f9f9f9; color: #666; font-weight: 600; }
.text-center { text-align: center; }
.empty-state { color: #aaa; font-style: italic; padding: 40px; }

.badge { background: #eef2ff; color: #6C63FF; padding: 4px 10px; border-radius: 15px; font-weight: bold; font-size: 0.85rem; }

/* ML Section */
.control-panel { background: white; padding: 25px; border-radius: 15px; border: 1px solid #eee; display: flex; justify-content: space-between; align-items: center; margin-bottom: 25px; }
.btn-run { background: #6C63FF; color: white; border: none; padding: 12px 25px; border-radius: 50px; font-weight: bold; cursor: pointer; }
.actions {
  display: flex;
  gap: 12px;
  align-items: center;
}

.btn-secondary {
  background: #2C3E50;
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
.btn-run:disabled { opacity: 0.7; }
.alert-success { background: #d1fae5; color: #065f46; padding: 15px; border-radius: 10px; margin-bottom: 25px; border: 1px solid #a7f3d0; }

.comparison-table { width: 100%; border-collapse: collapse; margin-top: 15px; }
.comparison-table th { background: #f8f9fa; padding: 12px; text-align: left; border-bottom: 2px solid #ddd; }
.comparison-table td { padding: 12px; border-bottom: 1px solid #eee; }
.winner-row { background-color: #f0fdf4; border-left: 4px solid #00BFA6; }

/* Animation */
.fade-in { animation: fadeIn 0.3s ease-out; }
@keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }

.status-done{
  background:#d1fae5;
  color:#065f46;
  padding:5px 10px;
  border-radius:15px;
  font-size:0.8rem;
  font-weight:600;
}
</style>