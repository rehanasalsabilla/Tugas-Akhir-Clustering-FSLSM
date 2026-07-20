# 📊 FSLSM Learning Style Clustering System
![Python](https://img.shields.io/badge/Python-3.11-blue)
![Django](https://img.shields.io/badge/Django-5.x-success)
![Vue](https://img.shields.io/badge/Vue-3.x-brightgreen)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-blue)
![Docker](https://img.shields.io/badge/Docker-Enabled-2496ED)

## 📌 Deskripsi Sistem
Sistem ini merupakan aplikasi berbasis web yang dikembangkan untuk mengidentifikasi karakteristik gaya belajar mahasiswa menggunakan Felder-Silverman Learning Style Model (FSLSM). Mahasiswa mengisi kuesioner Index of Learning Styles (ILS), kemudian sistem mengelompokkan mahasiswa berdasarkan kemiripan karakteristik gaya belajar menggunakan pendekatan unsupervised machine learning. Hasil clustering selanjutnya digunakan untuk menghasilkan interpretasi karakteristik kelompok serta rekomendasi strategi pembelajaran yang dapat dimanfaatkan oleh mahasiswa maupun tutor.

#### Website ini menyediakan fitur:
	• Pengisian kuesioner FSLSM oleh mahasiswa
	• Penyimpanan data respon ke database PostgreSQL
	• Analisis gaya belajar menggunakan algoritma clustering
	• Dashboard visualisasi hasil analisis untuk mentor
	• Chatbot interaktif untuk membantu proses pengisian kuesioner

## ✨ Fitur Sistem
#### 👩‍🎓 Fitur Siswa
	• Pengisian Kuesioner ILS (FSLSM)
    Mahasiswa mengisi kuesioner melalui chatbot berbasis rule-based yang memandu proses pengisian pertanyaan.
	• Dashboard Hasil Analisis Gaya Belajar
    Setelah proses clustering dilakukan, mahasiswa dapat melihat:
		○ Cluster tempat mereka berada
		○ Karakteristik gaya belajar berdasarkan hasil analisis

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
#### Backend
	• Django
	• Django REST Framework
#### Frontend
	• Vue.js
	• Vite
#### Database
	• PostgreSQL
#### Deployment
	• Docker
	• Docker Compose
#### Machine Learning
	• Python
	• UMAP + HDBSCAN (algoritma yang diusulkan) – pipeline reduksi dimensi dan clustering berbasis density untuk mengidentifikasi pola gaya belajar dari data kuesioner
	• K-Means++ – algoritma clustering berbasis centroid dengan inisialisasi yang lebih optimal
	• Fuzzy C-Means (FCM) – metode clustering berbasis fuzzy yang memungkinkan satu data memiliki tingkat keanggotaan pada beberapa cluster


## 📦 Requirements
Sebelum menjalankan aplikasi, pastikan beberapa software berikut telah terinstall pada sistem.
#### Docker
Aplikasi ini dijalankan menggunakan Docker dan Docker Compose untuk memastikan environment yang konsisten saat deployment.
Install Docker Desktop melalui:
```
https://www.docker.com/products/docker-desktop
```
Setelah instalasi selesai, pastikan Docker telah terpasang dengan benar dengan menjalankan perintah berikut:
```
docker --version
docker compose version
```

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
backend/
frontend/
docker-compose.yml
.gitignore
.dockerignore
README.md
```

#### 2️⃣ Konfigurasi Environment
Buat file ``.env`` pada root project.
File ini digunakan untuk konfigurasi database PostgreSQL yang digunakan oleh backend Django.
Isi .env:
```
POSTGRES_DB=fslsm_chatbot
POSTGRES_USER=postgres
POSTGRES_PASSWORD=admin1234
POSTGRES_HOST=db
```
Penjelasan Environment Variable
| Variable | Deskripsi |
|----------|-----------|
| `POSTGRES_DB` | Nama database PostgreSQL |
| `POSTGRES_USER` | Username database |
| `POSTGRES_PASSWORD` | Password database |
| `POSTGRES_HOST` | Host database (service docker) |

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
Jika database dijalankan pertama kali, jalankan migrasi Django untuk membuat tabel database.
```docker compose exec backend python manage.py migrate```

Perintah ini akan membuat tabel:
```
auth_user
authentication_user
chatbot_*
django_admin_log
```

#### 7️⃣ Membuat Superuser Django
Untuk mengakses Django Admin, buat akun administrator.
```docker compose exec backend python manage.py createsuperuser```

#### 8️⃣ Akses Aplikasi
Setelah semua service berjalan, aplikasi dapat diakses melalui browser.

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


## 🧪 Pengujian Aplikasi
	1. Buka aplikasi frontend
  ```http://localhost:5173```
	1. Login atau registrasi akun
	2. Isi kuesioner gaya belajar
	3. Data respon akan disimpan ke database PostgreSQL
	4. Data akan digunakan untuk analisis clustering gaya belajar

## ⚠️ Troubleshooting
Cek Log Container
Jika terjadi error:
``docker compose logs``
atau:
``docker compose logs backend``

#### Rebuild Docker
Jika terjadi masalah pada dependency:
```
docker compose down
docker compose up --build
```

## 👤 Developer
```
Nama : Rehana Putri Salsabilla
NRP  : 5027221015
Institut Teknologi Sepuluh Nopember
Departemen Teknologi Informasi
```

📌 Catatan
Repository GitHub:
```https://github.com/rehanasalsabilla/Tugas-Akhir-Clustering-FSLSM```
Deployment menggunakan Docker Compose untuk memastikan environment aplikasi konsisten pada server VPS.
