# 📊 FSLSM Learning Style Clustering System
![Python](https://img.shields.io/badge/Python-3.11-blue)
![Django](https://img.shields.io/badge/Django-5.x-success)
![Vue](https://img.shields.io/badge/Vue-3.x-brightgreen)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-blue)
![Docker](https://img.shields.io/badge/Docker-Enabled-2496ED)

## 📌 Deskripsi Sistem
Sistem ini merupakan aplikasi berbasis web yang dikembangkan sebagai bagian dari penelitian Tugas Akhir untuk mengidentifikasi dan memetakan karakteristik gaya belajar siswa menggunakan **Felder-Silverman Learning Style Model (FSLSM)**. Siswa mengisi kuesioner **Index of Learning Styles (ILS)** melalui chatbot berbasis web, kemudian sistem mengelompokkan siswa berdasarkan kemiripan karakteristik gaya belajar menggunakan pendekatan unsupervised machine learning.

Penelitian ini menerapkan **comparative clustering framework** yang membandingkan 8 model clustering pada dua ruang input (data terstandarisasi dan hasil reduksi dimensi UMAP), dengan **UMAP + HDBSCAN** sebagai metode usulan penelitian. Hasil clustering digunakan untuk menghasilkan interpretasi karakteristik kelompok serta rekomendasi strategi pembelajaran yang dapat dimanfaatkan oleh siswa maupun tutor

#### Website ini menyediakan fitur:
	• Pengisian kuesioner FSLSM oleh mahasiswa
	• Penyimpanan data respon ke database PostgreSQL
	• Analisis gaya belajar menggunakan algoritma clustering
	• Dashboard visualisasi hasil analisis untuk mentor
	• Chatbot interaktif untuk membantu proses pengisian kuesioner

## ✨ Fitur Sistem
#### 👩‍🎓 Fitur Siswa
	• Pengisian Kuesioner ILS (FSLSM)
    Siswa mengisi kuesioner 44 pertanyaan melalui chatbot berbasis rule-based yang memandu proses pengisian secara bertahap.
	• Dashboard Hasil Analisis Gaya Belajar
    Setelah proses clustering dilakukan, mahasiswa dapat melihat:
		○ Profil gaya belajar pada 4 dimensi FSLSM
		○ Cluster tempat mereka berada
		○ Karakteristik kelompok gaya belajar
		○ Rekomendasi strategi pembelajaran personal

#### 👨‍🏫 Fitur Tutor
	• Dashboard Overview
    Menampilkan informasi umum seperti:
		○ Jumlah mahasiswa yang telah mengisi kuesioner
		○ Data mahasiswa yang telah mengisi
	• Dashboard Analisis Clustering
    Tutor dapat menjalankan proses analisis machine learning untuk melakukan pengelompokan gaya belajar mahasiswa.
	• Evaluasi dan Perbandingan Algoritma Clustering
    Sistem menyediakan analisis menggunakan beberapa algoritma clustering:
		○ UMAP + HDBSCAN
		○ Fuzzy C-Means (FCM)
		○ K-Means++
    Dashboard analisis menampilkan:
		○ Hasil pengelompokan cluster
		○ Metrik evaluasi internal clustering
		○ Perbandingan performa algoritma untuk menentukan metode yang paling optimal.
	Evaluasi dan Perbandingan Algoritma
	  Sistem membandingkan 8 model clustering:
	  ○ UMAP + HDBSCAN *(metode usulan — terbaik)*
	  ○ UMAP + K-Means++
	  ○ UMAP + FCM
	  ○ UMAP + DBSCAN
	  ○ K-Means++
	  ○ Fuzzy C-Means (FCM)
	  ○ DBSCAN
	  ○ HDBSCAN
	Pengelompokan Dinamis (Dynamic Grouping):
	  ○ Tutor dapat mengatur jumlah kelompok sesuai kebutuhan kelas menggunakan mekanisme *condensed tree cutting* tanpa perlu menjalankan ulang clustering dari awal.
	Tab Hasil Kelas:
	  ○ Menampilkan distribusi cluster, karakteristik setiap kelompok, rekomendasi strategi pembelajaran per kelas, dan daftar siswa per kelas.

#### Arsitektur Sistem :
<img width="1920" height="1080" alt="Interaksi" src="https://github.com/user-attachments/assets/43df633c-a0c4-4599-b545-aeb383e2b25c" />

#### Metode Penelitian :
<img width="923" height="624" alt="Tahapan Metodologi Penelitian drawio (5)" src="https://github.com/user-attachments/assets/2bacce5a-08ce-411d-a85b-b4971765da99" />


## 📑 Daftar Isi
1. [📌 Deskripsi Sistem](#-deskripsi-sistem)
2. [✨ Fitur Sistem](#-fitur-sistem)
3. [🛠 Teknologi yang Digunakan](#-teknologi-yang-digunakan)
4. [📦 Requirements](#-requirements)
5. [🚀 Deployment / Menjalankan Aplikasi](#-deployment--menjalankan-aplikasi)
6. [🌐 Port dan Service yang Digunakan](#-port-dan-service-yang-digunakan)
7. [🧪 Pengujian Aplikasi](#-pengujian-aplikasi)
8. [⚠️ Troubleshooting](#-troubleshooting)
9. [👤 Developer](#-developer)


## 🛠 Teknologi yang Digunakan

### Backend
| Teknologi | Versi | Fungsi |
|-----------|-------|--------|
| Python | 3.12.13 | Bahasa pemrograman utama |
| Django | 5.x | Web framework backend |
| Django REST Framework | latest | REST API |
| Gunicorn | latest | WSGI server (production) |

### Frontend
| Teknologi | Versi | Fungsi |
|-----------|-------|--------|
| Vue.js | 3.x | Framework frontend |
| Vite | latest | Build tool & dev server |
| JavaScript | ES2022+ | Bahasa pemrograman frontend |

### Database & Deployment
| Teknologi | Versi | Fungsi |
|-----------|-------|--------|
| PostgreSQL | 15 | Database utama |
| Docker | latest | Containerization |
| Docker Compose | latest | Orkestrasi multi-container |
| Cloudflare | — | DNS, CDN, keamanan akses |

### Machine Learning & Data Science
| Library | Versi | Fungsi |
|---------|-------|--------|
| Python | 3.12.13 | Runtime |
| NumPy | 2.0.2 | Komputasi numerik & array |
| Pandas | latest | Manipulasi dataset |
| Scikit-learn | 1.6.1 | K-Means++, DBSCAN, Z-Score, metrik evaluasi |
| Scikit-fuzzy | latest | Fuzzy C-Means (FCM) |
| UMAP-learn | 0.5.12 | Reduksi dimensi UMAP |
| HDBSCAN | 0.8.44 | Density-based clustering & condensed tree |
| Numba | 0.60.0 | JIT compiler (dependensi UMAP/HDBSCAN) |
| Matplotlib | latest | Visualisasi data |
| Seaborn | latest | Visualisasi statistik |
| Joblib | latest | Serialisasi model (.pkl) |
| SciPy | latest | Komputasi saintifik pendukung |

### Development Tools
| Tools | Fungsi |
|-------|--------|
| Visual Studio Code | IDE pengembangan |
| Google Colab | Eksperimen notebook ML |
| Google Chrome | Pengujian aplikasi web |
| GitHub | Version control |

---

## 📦 Requirements

### Sistem Operasi
- Windows 10/11 (64-bit) — *environment pengembangan*
- Linux/Ubuntu — *environment deployment server*

### Software yang Wajib Diinstall
**Docker Desktop** (termasuk Docker Compose):
```
https://www.docker.com/products/docker-desktop
```
Verifikasi instalasi:
```bash
docker --version
docker compose version
```

### Spesifikasi Minimum Server (Deployment)
- RAM: 4 GB (rekomendasi 8 GB untuk proses clustering)
- Storage: 10 GB free space
- CPU: 2 core (rekomendasi 4 core)

---

## 🚀 Deployment / Menjalankan Aplikasi
Berikut langkah-langkah untuk menjalankan aplikasi menggunakan Docker Compose.
#### 1️⃣ Clone Repository
Clone repository dari GitHub ke server atau komputer lokal.
```
git clone https://github.com/rehanasalsabilla/Tugas-Akhir-Clustering-FSLSM.git
cd Tugas-Akhir-Clustering-FSLSM
```
Pastikan struktur project terlihat seperti berikut:
```
Tugas-Akhir-Clustering-FSLSM/
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── manage.py
│   └── ...
├── frontend/
│   ├── Dockerfile
│   ├── package.json
│   └── ...
├── docker-compose.yml
├── .env               ← buat manual (lihat langkah 2)
├── .gitignore
├── .dockerignore
└── README.md
```

#### 2️⃣ Konfigurasi Environment
Buat file `.env` di root project:
```bash
# Database
POSTGRES_DB=fslsm_chatbot
POSTGRES_USER=postgres
POSTGRES_PASSWORD=admin1234
POSTGRES_HOST=db
POSTGRES_PORT=5432

# Django
DJANGO_SECRET_KEY=your-secret-key-here
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1

# CORS (sesuaikan dengan domain frontend)
CORS_ALLOWED_ORIGINS=http://localhost:5173
```

> ⚠️ **Penting:** Ganti `DJANGO_SECRET_KEY` dengan string acak yang kuat. Jangan gunakan nilai default untuk deployment production.

| Variable | Deskripsi | Default |
|----------|-----------|---------|
| `POSTGRES_DB` | Nama database PostgreSQL | `fslsm_chatbot` |
| `POSTGRES_USER` | Username database | `postgres` |
| `POSTGRES_PASSWORD` | Password database | `admin1234` |
| `POSTGRES_HOST` | Host database (service docker) | `db` |
| `POSTGRES_PORT` | Port database | `5432` |
| `DJANGO_SECRET_KEY` | Secret key Django | *wajib diganti* |
| `DJANGO_DEBUG` | Mode debug | `False` |
| `DJANGO_ALLOWED_HOSTS` | Host yang diizinkan | `localhost` |

#### 3️⃣ Build Docker Image
Build image untuk backend dan frontend.
```docker compose build```

##### Output :
```
[+] Building ...
 => backend image built
 => frontend image built
```

Docker akan membaca:
``backend/Dockerfile``
``frontend/Dockerfile``
dan membuat image container untuk masing-masing service.

#### 4️⃣ Jalankan Container
Jalankan semua service menggunakan Docker Compose.
```docker compose up -d```

Output :
```
[+] Running 3/3
 ✔ postgres_db
 ✔ django_backend
 ✔ vue_frontend
```
Service yang Dijalankan
| Service | Fungsi |
|--------|--------|
| `postgres_db` | Database PostgreSQL |
| `django_backend` | Backend API Django |
| `vue_frontend` | Frontend Vue.js |

#### 5️⃣ Verifikasi Container Berjalan
Cek status container:
``docker compose ps``

Output Status Container :
| NAME | IMAGE | STATUS |
|------|------|--------|
| `django_backend` | `ta_rehana_new-backend` | Up |
| `vue_frontend` | `ta_rehana_new-frontend` | Up |
| `postgres_db` | `postgres:15` | Up |

Jika semua container berstatus Up, maka aplikasi sudah berjalan.

#### 6️⃣ Jalankan Migrasi Database
Jalankan saat pertama kali setup atau setelah ada perubahan model:
```bash
docker compose exec backend python manage.py migrate
```

Tabel yang dibuat:
```
auth_user, authentication_user
chatbot_question, chatbot_response, chatbot_session
clustering_session, clustering_result, cluster_profile
django_admin_log, ...
```

#### 7️⃣ Membuat Superuser Django
Untuk mengakses Django Admin, buat akun administrator.
```docker compose exec backend python manage.py createsuperuser```

#### 8️⃣ Akses Aplikasi
Setelah semua service berjalan, aplikasi dapat diakses melalui browser.
| Interface | URL | Pengguna |
|-----------|-----|----------|
| **Aplikasi Web (Frontend)** | `http://localhost:5173` | Siswa & Tutor |
| **Backend API** | `http://localhost:8000` | Internal / Pengembang |
| **Django Admin** | `http://localhost:8000/admin` | Administrator |


##### Frontend (Aplikasi Web)
``http://localhost:5173``
**Digunakan oleh:**
	• siswa untuk mengisi kuesioner FSLSM dan melihat hasil analisis gaya belajar
	• Tutor menjalankan clustering dan melihat hasil clustering

##### Backend API (Django)
``http://localhost:8000``
**Digunakan untuk:**
	• REST API backend
	• komunikasi dengan frontend

##### Django Admin
``http://localhost:8000/admin``
**Digunakan untuk:**
	• mengelola data pengguna
	• melihat data respon kuesioner
	• mengelola data sistem

#### 9️⃣ Menghentikan Aplikasi
Untuk menghentikan seluruh container:
docker compose down

Untuk menjalankan kembali:
``docker compose up -d``

## 🌐 Port dan Service yang Digunakan
| Service | Port | Deskripsi |
|--------|------|-----------|
| Frontend (Vue) | `5173` | Interface aplikasi |
| Backend (Django API) | `8000` | REST API server |
| PostgreSQL | `5432` | Database server |

### Model yang Tersedia

| Model | Input | Kelebihan |
|-------|-------|-----------|
| **UMAP + HDBSCAN** *(terbaik)* | X_umap | Cluster adaptif, deteksi outlier, tidak perlu tentukan k |
| UMAP + K-Means++ | X_umap | Stabil, cepat, dengan UMAP |
| UMAP + FCM | X_umap | Soft assignment, cocok untuk overlap preferensi |
| UMAP + DBSCAN | X_umap | Berbasis densitas |
| K-Means++ | X_scaled | Baseline centroid-based |
| Fuzzy C-Means | X_scaled | Soft clustering |
| DBSCAN | X_scaled | Berbasis densitas tanpa reduksi |
| HDBSCAN | X_scaled | Hierarkis berbasis densitas |

### File Model (pkl)
Hasil tuning disimpan di Google Drive dan di-load oleh sistem:

| File | Isi |
|------|-----|
| `scaler.pkl` | StandardScaler yang di-fit pada data primer |
| `umap_reducer.pkl` | UMAP reducer (n_neighbors=5, min_dist=0.25) |
| `X_umap_train.pkl` | Embedding UMAP data training (245 siswa, sorted by user_id) |
| `student_info_train.pkl` | Daftar user_id terurut, sinkron dengan X_umap_train |

---

## 🧪 Pengujian Aplikasi
	1. Buka aplikasi frontend
  ```http://localhost:5173```
	1. Login atau registrasi akun
	2. Isi kuesioner gaya belajar
	3. Data respon akan disimpan ke database PostgreSQL
	4. Data akan digunakan untuk analisis clustering gaya belajar

### Komponen yang Diuji
| Antarmuka | Komponen | Status |
|-----------|----------|--------|
| Dashboard Siswa | Profil Gaya Belajar | ✅ Berhasil |
| Dashboard Siswa | Hasil Cluster & Karakteristik | ✅ Berhasil |
| Dashboard Siswa | Rekomendasi Pembelajaran | ✅ Berhasil |
| Dashboard Tutor | Tab Overview | ✅ Berhasil |
| Dashboard Tutor | Tab Data Siswa | ✅ Berhasil |
| Dashboard Tutor | Tab Hasil Kelas | ✅ Berhasil |

### Hasil Validasi Pengguna
| Kelompok | Responden | Rata-rata | Persentase |
|----------|-----------|-----------|------------|
| Tutor | 3 orang | 4,53 / 5,00 | 90,7% |
| Siswa | 50 orang | 4,33 / 5,00 | 86,6% |

---

## ⚠️ Troubleshooting

### Cek Log Container
```bash
# Semua service
docker compose logs

# Service tertentu
docker compose logs backend
docker compose logs frontend
docker compose logs db
```

### Rebuild Docker (jika ada perubahan dependency)
```bash
docker compose down
docker compose up --build
```

### Reset Database
```bash
docker compose down -v
docker compose up -d
docker compose exec backend python manage.py migrate
docker compose exec backend python manage.py createsuperuser
```

### Container tidak mau start
```bash
# Cek apakah port sudah digunakan
netstat -an | grep "5173\|8000\|5432"

# Atau ganti port di docker-compose.yml
```

### Error pada proses clustering
- Pastikan minimal ada 5 siswa yang telah mengisi kuesioner (sesuai `min_cluster_size=5` pada HDBSCAN)
- Cek log backend: `docker compose logs backend`

---

## 📊 Hasil Penelitian

### Dataset
- **Data Primer:** 245 siswa Bimbingan Belajar Genza Kauman, Tulungagung
- **Data Sintetis:** 490 data (augmentasi dari data primer, N_AUGMENT=2)
- **Total:** 735 data untuk evaluasi konsistensi model

### Performa Model Terbaik (UMAP + HDBSCAN)

| Dataset | Cluster | Noise | Silhouette (SI) | DBI | CHI | CS |
|---------|---------|-------|-----------------|-----|-----|----|
| Primer (245) | 22 | 13,1% | 0,4945 | 0,6029 | 374,08 | 3,0000 |
| Sintetis (735) | 62 | 10,2% | 0,6284 | 0,4430 | 3259,42 | 3,0000 |

### Kontribusi UMAP terhadap Kualitas Clustering
- Silhouette Score rata-rata naik **+78,7%**
- Davies-Bouldin Index rata-rata turun **−51,4%**
- Calinski-Harabasz Index rata-rata naik **+267,9%**

---

## 👤 Developer

```
Nama  : Rehana Putri Salsabilla
NRP   : 5027221015
Email : rehanaputri80@gmail.com
```

**Institut Teknologi Sepuluh Nopember (ITS)**
Departemen Teknologi Informasi
Surabaya, 2026

**Dosen Pembimbing:**
- Hafara Firdausi, S.Kom., M.Kom.
- Dr. Rizka Wakhidatus Sholikah, S.Kom.

---

📌 Catatan
Repository GitHub:
```https://github.com/rehanasalsabilla/Tugas-Akhir-Clustering-FSLSM```
Deployment menggunakan Docker Compose untuk memastikan environment aplikasi konsisten pada server VPS.
