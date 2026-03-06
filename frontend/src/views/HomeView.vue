<template>
  <div class="home-container">
    
    <section class="hero">
      <div class="hero-content">
        <h1 class="animate-fade-up">Bimbel Pintar <span class="highlight">Masa Depan</span></h1>
        <p class="animate-fade-up delay-1">
          Platform bimbingan belajar pertama yang menggunakan 
          <strong>Artificial Intelligence</strong> untuk mendeteksi gaya belajar unikmu.
        </p>
        <div class="cta-buttons animate-fade-up delay-2">
          <RouterLink to="/register" class="btn-primary">Mulai Sekarang 🚀</RouterLink>
          <a href="#features" class="btn-secondary">Pelajari Metodenya</a>
        </div>
      </div>
      <div class="hero-image animate-float">
        🧠✨📊
      </div>
    </section>

    <section id="features" class="role-section">
      <h2 class="section-title">Siapa Kamu?</h2>
      
      <div class="cards-wrapper">
        <RouterLink to="/register" class="role-card student-card">
          <div class="icon">🎒</div>
          <h3>Saya Siswa</h3>
          <p>Ingin tahu gaya belajarku dan mendapatkan materi yang pas.</p>
          <span class="link-arrow">Daftar Siswa &rarr;</span>
        </RouterLink>

        <RouterLink to="/register" class="role-card tutor-card">
          <div class="icon">👨‍🏫</div>
          <h3>Saya Tutor</h3>
          <p>Ingin mengelola kelas dan analisis data gaya belajar siswa.</p>
          <span class="link-arrow">Masuk Dashboard &rarr;</span>
        </RouterLink>
      </div>
    </section>

  </div>
</template>

<style scoped>
/* Layout Utama */
.home-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

/* HERO SECTION */
.hero {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 80px 0;
  min-height: 50vh;
}

.hero-content {
  max-width: 600px;
}

h1 {
  font-size: 3.5rem;
  line-height: 1.1;
  margin-bottom: 20px;
  color: var(--dark);
}

.highlight {
  color: var(--primary-purple);
  background: linear-gradient(120deg, rgba(108, 99, 255, 0.1) 0%, rgba(108, 99, 255, 0.1) 100%);
  background-repeat: no-repeat;
  background-size: 100% 40%;
  background-position: 0 88%;
}

p {
  font-size: 1.2rem;
  color: #666;
  margin-bottom: 40px;
  line-height: 1.6;
}

.hero-image {
  font-size: 8rem; /* Ukuran Emoji */
  user-select: none;
}

/* TOMBOL */
.cta-buttons { display: flex; gap: 20px; }

.btn-primary {
  background-color: var(--primary-purple);
  color: white;
  padding: 15px 30px;
  border-radius: 50px;
  text-decoration: none;
  font-weight: bold;
  box-shadow: 0 4px 15px rgba(108, 99, 255, 0.3);
  transition: transform 0.2s;
}

.btn-secondary {
  background-color: transparent;
  color: var(--dark);
  border: 2px solid #ddd;
  padding: 13px 30px;
  border-radius: 50px;
  text-decoration: none;
  font-weight: bold;
  transition: all 0.2s;
}

.btn-primary:hover { transform: translateY(-3px); }
.btn-secondary:hover { border-color: var(--dark); }

/* ROLE SECTION */
.role-section {
  padding: 60px 0 100px 0;
  text-align: center;
}

.section-title {
  font-size: 2rem;
  margin-bottom: 50px;
  color: var(--dark);
}

.cards-wrapper {
  display: flex;
  justify-content: center;
  gap: 30px;
  flex-wrap: wrap;
}

.role-card {
  background: white;
  width: 300px;
  padding: 40px;
  border-radius: 20px;
  text-decoration: none;
  color: var(--dark);
  border: 1px solid #eee;
  box-shadow: 0 10px 30px rgba(0,0,0,0.05);
  transition: all 0.3s ease;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.role-card .icon { font-size: 3rem; margin-bottom: 20px; }
.role-card h3 { font-size: 1.5rem; margin: 10px 0; }
.role-card p { color: #888; margin-bottom: 30px; font-size: 0.95rem; }
.link-arrow { font-weight: bold; color: var(--primary-purple); margin-top: auto; }

/* Warna khusus kartu */
.student-card:hover { transform: translateY(-10px); border-color: var(--fun-teal); }
.student-card:hover .link-arrow { color: var(--fun-teal); }

.tutor-card:hover { transform: translateY(-10px); border-color: var(--primary-purple); }

/* ANIMASI CSS SEDERHANA */
.animate-fade-up { animation: fadeUp 0.8s ease-out forwards; opacity: 0; transform: translateY(20px); }
.delay-1 { animation-delay: 0.2s; }
.delay-2 { animation-delay: 0.4s; }

@keyframes fadeUp {
  to { opacity: 1; transform: translateY(0); }
}

.animate-float { animation: float 3s ease-in-out infinite; }
@keyframes float {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-20px); }
}
</style>