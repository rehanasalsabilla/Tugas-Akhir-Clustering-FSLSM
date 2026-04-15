<template>
  <div class="home-container">

    <section class="hero">
      <div class="hero-content">
        <h1 class="animate-fade-up">
          Learning Style Mapping Website - FSLSM
        </h1>

        <p class="animate-fade-up delay-1">
          <strong>Conduct learning style mapping to get learning strategies that suit each student's learning style</strong>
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

/* LOGO */
.logo-container {
  padding: 20px 0;
}

.logo-container img {
  height: 60px;
}

/* HERO SECTION */
.hero {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 60px 0;
  min-height: 50vh;
}

.hero-content {
  max-width: 600px;
}

h1 {
  font-size: 2.8rem;
  line-height: 1.2;
  margin-bottom: 20px;
  color: #141414; /* text dark */
}

p {
  font-size: 1.2rem;
  color: #555;
  margin-bottom: 40px;
  line-height: 1.6;
}

.hero-image {
  font-size: 7rem;
  user-select: none;
}

/* TOMBOL */
.cta-buttons { display: flex; gap: 20px; }

.btn-primary {
  background-color: #0D21A1;
  color: white;
  padding: 15px 30px;
  border-radius: 50px;
  text-decoration: none;
  font-weight: bold;
  box-shadow: 0 4px 15px rgba(13, 33, 161, 0.3);
  transition: all 0.2s;
}

.btn-primary:hover {
  background-color: #011638;
  transform: translateY(-3px);
}

.btn-secondary {
  background-color: transparent;
  color: #141414;
  border: 2px solid #ccc;
  padding: 13px 30px;
  border-radius: 50px;
  text-decoration: none;
  font-weight: bold;
  transition: all 0.2s;
}

.btn-secondary:hover {
  border-color: #0D21A1;
  color: #0D21A1;
}

/* ROLE SECTION */
.role-section {
  padding: 60px 0 100px 0;
  text-align: center;
}

.section-title {
  font-size: 2rem;
  margin-bottom: 50px;
  color: #141414;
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
  color: #141414;
  border: 1px solid #eee;
  box-shadow: 0 10px 30px rgba(0,0,0,0.05);
  transition: all 0.3s ease;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.role-card .icon { font-size: 3rem; margin-bottom: 20px; }
.role-card h3 { font-size: 1.5rem; margin: 10px 0; }
.role-card p { color: #777; margin-bottom: 30px; font-size: 0.95rem; }

/* LINK */
.link-arrow {
  font-weight: bold;
  color: #0D21A1;
  margin-top: auto;
}

/* Hover */
.student-card:hover {
  transform: translateY(-10px);
  border-color: #EEC643;
}

.student-card:hover .link-arrow {
  color: #EEC643;
}

.tutor-card:hover {
  transform: translateY(-10px);
  border-color: #0D21A1;
}

/* ANIMASI */
.animate-fade-up {
  animation: fadeUp 0.8s ease-out forwards;
  opacity: 0;
  transform: translateY(20px);
}

.delay-1 { animation-delay: 0.2s; }
.delay-2 { animation-delay: 0.4s; }

@keyframes fadeUp {
  to { opacity: 1; transform: translateY(0); }
}

.animate-float {
  animation: float 3s ease-in-out infinite;
}

@keyframes float {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-20px); }
}

/* ===================================== */
/* ===== TABLET (<= 768px) ===== */
/* ===================================== */
@media (max-width: 768px) {

  .hero {
    flex-direction: column;
    text-align: center;
    gap: 30px;
    padding: 40px 0;
  }

  .hero-content {
    max-width: 100%;
  }

  h1 {
    font-size: 2.2rem;
  }

  p {
    font-size: 1rem;
  }

  .hero-image {
    font-size: 5rem;
  }

  .cta-buttons {
    justify-content: center;
    flex-wrap: wrap;
  }

  .btn-primary,
  .btn-secondary {
    padding: 12px 20px;
    font-size: 0.9rem;
  }

  .section-title {
    font-size: 1.6rem;
  }

  .cards-wrapper {
    gap: 20px;
  }

  .role-card {
    width: 260px;
    padding: 30px;
  }
}


/* ===================================== */
/* ===== MOBILE (<= 480px) ===== */
/* ===================================== */
@media (max-width: 480px) {

  .home-container {
    padding: 0 15px;
  }

  .hero {
    padding: 30px 0;
  }

  h1 {
    font-size: 1.8rem;
  }

  p {
    font-size: 0.95rem;
    margin-bottom: 25px;
  }

  .hero-image {
    font-size: 4rem;
  }

  /* tombol jadi vertikal */
  .cta-buttons {
    flex-direction: column;
    gap: 10px;
  }

  .btn-primary,
  .btn-secondary {
    width: 100%;
    text-align: center;
  }

  .role-section {
    padding: 40px 0 60px 0;
  }

  .section-title {
    font-size: 1.4rem;
    margin-bottom: 30px;
  }

  /* card full width */
  .role-card {
    width: 100%;
    padding: 25px;
  }

  .role-card h3 {
    font-size: 1.3rem;
  }

  .role-card p {
    font-size: 0.9rem;
  }
}


/* ===================================== */
/* ===== MOBILE KECIL (<= 360px) ===== */
/* ===================================== */
@media (max-width: 360px) {

  h1 {
    font-size: 1.6rem;
  }

  .hero-image {
    font-size: 3.5rem;
  }

  .btn-primary,
  .btn-secondary {
    font-size: 0.8rem;
    padding: 10px;
  }
}
</style>