<template>
  <div class="chatbot-container">
    <div class="chat-header">
      <div class="avatar">🤖</div>

      <div class="info">
        <h3>Asisten FSLSM</h3>

        <p v-if="!isFinished">
          Jawab pertanyaan untuk mengetahui gaya belajarmu.
        </p>

        <p v-else>Analisis Selesai! ✅</p>

        <!-- ✅ PROGRESS TEXT -->
        <small v-if="!isFinished">
          Soal {{ progressText }}
        </small>
      </div>
    </div>

<!-- ✅ PROGRESS BAR -->
<div v-if="!isFinished" class="progress-wrapper">
  <div
    class="progress-bar"
    :style="{ width: progressPercent + '%' }"
  ></div>
</div>

    <div class="chat-body" ref="chatBody">
      <div v-for="(msg, index) in messages" :key="index" class="message" :class="msg.sender">
        <div class="bubble">{{ msg.text }}</div>
      </div>

      <div v-if="loading" class="message bot">
        <div class="bubble loading">Sedang mengetik...</div>
      </div>
    </div>

    <div class="chat-footer" v-if="!isFinished && currentQuestion">
      <div class="options-grid">

        <button
          v-for="opt in currentQuestion.options"
          :key="opt.label"
          @click="handleAnswer(opt)"
          class="btn-option"
        >
          {{ opt.text }}
        </button>

      </div>
    </div>

    <div class="chat-footer finished" v-if="isFinished">
      <button @click="$router.push({ name: 'student-home' })" class="btn-finish">
        📊 Lihat Hasil Analisis di Dashboard
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick, computed } from 'vue'
import axios from 'axios'

/* ================= CONFIG ================= */
const STORAGE_KEY = "ils_progress"

/* ================= CHAT STATE ================= */
const messages = ref([
  { sender: 'bot', text: 'Halo! Saya akan membantumu menganalisis gaya belajar (ILS).' },
  { sender: 'bot', text: 'Pilih jawaban yang paling sesuai dengan kebiasaan belajarmu ya.' }
])

const loading = ref(false)
const isFinished = ref(false)
const chatBody = ref(null)

const questions = ref([])
const currentQuestion = ref(null)
const currentQuestionIndex = ref(0)

/* ✅ YANG DISIMPAN = JAWABAN USER */
const answers = ref([])

/**************** PROGRESS BAR DYNAMIC ****************/
const progressPercent = computed(() => {
  if (!questions.value.length) return 0
  return Math.round(
    ((currentQuestionIndex.value + 1) / questions.value.length) * 100
  )
})

const progressText = computed(() => {
  if (!questions.value.length) return ""
  return `${currentQuestionIndex.value + 1} / ${questions.value.length}`
})


/* ================= SAVE PROGRESS ================= */
const saveProgress = () => {
  localStorage.setItem(
    STORAGE_KEY,
    JSON.stringify({
      answers: answers.value,
      index: currentQuestionIndex.value
    })
  )
}


/* ================= LOAD QUESTIONS + RESUME ================= */
onMounted(async () => {
  try {

    const res = await axios.get(
      `${import.meta.env.VITE_API_URL}/api/v1/questions/`
    )

    questions.value = res.data

    currentQuestion.value = questions.value[0]

    messages.value.push({
      sender: "bot",
      text: currentQuestion.value.text
    })

  } catch (err) {
    console.error("Load question gagal:", err)
  }
})


/* ================= HANDLE ANSWER ================= */
const handleAnswer = async (option) => {

  // tampilkan jawaban user
  messages.value.push({
    sender: 'user',
    text: option.text
  })

  // simpan jawaban
  answers.value.push({
  question_id: currentQuestion.value.id,
  score: option.score
})

  // ✅ AUTO SAVE
  saveProgress()

  loading.value = true
  await nextTick()
  scrollToBottom()

  setTimeout(() => {

    loading.value = false
    currentQuestionIndex.value++

    if (currentQuestionIndex.value < questions.value.length) {

      currentQuestion.value =
        questions.value[currentQuestionIndex.value]

      messages.value.push({
        sender: 'bot',
        text: currentQuestion.value.text
      })

    } else {
      finishQuiz()
    }

    scrollToBottom()

  }, 600)
}


/* ================= FINISH QUIZ ================= */
const finishQuiz = async () => {

  isFinished.value = true
  currentQuestion.value = null

  messages.value.push({
    sender: 'bot',
    text: "Terima kasih! Saya sedang menganalisis jawabanmu..."
  })

  try {

    const token = localStorage.getItem('userToken')

    await axios.post(
      `${import.meta.env.VITE_API_URL}/api/v1/submit/`,
      { answers: answers.value },
      {
        headers: {
          Authorization: `Token ${token}`
        }
      }
    )

    /* ✅ HAPUS PROGRESS SETELAH BERHASIL */
    localStorage.removeItem(STORAGE_KEY)

    messages.value.push({
      sender: 'bot',
      text: "✅ Analisis selesai! Hasil sudah tersimpan."
    })

  } catch (error) {
    console.error(error)

    messages.value.push({
      sender: 'bot',
      text: "⚠️ Gagal menyimpan data."
    })
  }

  scrollToBottom()
}


/* ================= AUTO SCROLL ================= */
const scrollToBottom = () => {
  if (chatBody.value) {
    chatBody.value.scrollTop =
      chatBody.value.scrollHeight
  }
}
</script>

<style scoped>
/* ===== Container ===== */
.chatbot-container {
  display: flex;
  flex-direction: column;
  height: 90vh;
  max-width: 600px;
  margin: 20px auto;
  background: white;
  border-radius: 16px;
  box-shadow: 0 10px 30px rgba(0,0,0,0.06);
  overflow: hidden;
  border: 1px solid #eee;
}

/* ===== Header ===== */
.chat-header {
  background: var(--primary);
  color: white;
  padding: 15px 20px;
  display: flex;
  align-items: center;
  gap: 15px;
}

.avatar {
  font-size: 1.8rem;
  background: rgba(255,255,255,0.2);
  width: 45px;
  height: 45px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
}

.chat-header h3 {
  margin: 0;
  font-size: 1.1rem;
}

.chat-header p {
  margin: 0;
  font-size: 0.8rem;
  opacity: 0.9;
}

/* ===== Progress Bar ===== */
.progress-wrapper {
  height: 6px;
  background: #eee;
  width: 100%;
}

.progress-bar {
  height: 100%;
  background: linear-gradient(90deg, var(--primary), var(--primary-dark));
  transition: width 0.3s ease;
}

/* ===== Chat Body ===== */
.chat-body {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 15px;
  background: #f9fafb;
}

/* Message */
.message {
  display: flex;
}

.message.bot {
  justify-content: flex-start;
}

.message.user {
  justify-content: flex-end;
}

/* Bubble */
.bubble {
  max-width: 80%;
  padding: 12px 16px;
  border-radius: 14px;
  font-size: 0.95rem;
  line-height: 1.4;
}

/* Bot bubble */
.message.bot .bubble {
  background: white;
  color: var(--text-dark);
  border-bottom-left-radius: 4px;
  box-shadow: 0 2px 5px rgba(0,0,0,0.05);
}

/* User bubble */
.message.user .bubble {
  background: var(--primary);
  color: white;
  border-bottom-right-radius: 4px;
}

/* Loading */
.loading {
  font-style: italic;
  color: #888;
  background: none !important;
  box-shadow: none !important;
  padding: 0;
}

/* ===== Footer ===== */
.chat-footer {
  padding: 20px;
  background: white;
  border-top: 1px solid #eee;
}

/* Options */
.options-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}

/* Button Option */
.btn-option {
  padding: 12px;
  border: 1px solid var(--primary);
  background: white;
  color: var(--primary);
  border-radius: 10px;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.2s;
}

.btn-option:hover {
  background: var(--primary);
  color: white;
  transform: translateY(-2px);
}

/* Finish Button */
.btn-finish {
  width: 100%;
  padding: 14px;
  background: var(--primary-dark);
  color: white;
  border: none;
  border-radius: 10px;
  font-weight: bold;
  cursor: pointer;
  transition: 0.2s;
}

.btn-finish:hover {
  opacity: 0.9;
}

/* ===== Responsive ===== */
@media (max-width: 480px) {
  .chatbot-container {
    height: 100vh;
    margin: 0;
    border-radius: 0;
  }

  .options-grid {
    grid-template-columns: 1fr;
  }
}

/* ===================================================== */
/* =============== RESPONSIVE TAMBAHAN ================== */
/* ===================================================== */

/* ===== Tablet (<= 768px) ===== */
@media (max-width: 768px) {
  .chatbot-container {
    max-width: 100%;
    margin: 10px;
    height: 92vh;
  }

  .chat-header {
    padding: 12px 15px;
    gap: 12px;
  }

  .chat-header h3 {
    font-size: 1rem;
  }

  .chat-header p,
  .chat-header small {
    font-size: 0.75rem;
  }

  .avatar {
    width: 40px;
    height: 40px;
    font-size: 1.5rem;
  }

  .chat-body {
    padding: 15px;
    gap: 12px;
  }

  .bubble {
    font-size: 0.9rem;
    padding: 10px 14px;
    max-width: 85%;
  }

  .chat-footer {
    padding: 15px;
  }

  .btn-option {
    padding: 10px;
    font-size: 0.9rem;
  }

  .btn-finish {
    padding: 12px;
    font-size: 0.95rem;
  }
}


/* ===== Mobile (<= 480px) ===== */
@media (max-width: 480px) {
  .chatbot-container {
    height: 100vh;
    margin: 0;
    border-radius: 0;
  }

  .chat-header {
    gap: 10px;
    padding: 10px 12px;
  }

  .avatar {
    width: 36px;
    height: 36px;
    font-size: 1.3rem;
  }

  .chat-header h3 {
    font-size: 0.95rem;
  }

  .chat-header p,
  .chat-header small {
    font-size: 0.7rem;
  }

  .chat-body {
    padding: 12px;
  }

  .bubble {
    font-size: 0.85rem;
    padding: 9px 12px;
    max-width: 90%;
  }

  /* tombol jadi 1 kolom */
  .options-grid {
    grid-template-columns: 1fr;
  }

  .btn-option {
    font-size: 0.85rem;
    padding: 10px;
  }

  .btn-finish {
    font-size: 0.9rem;
    padding: 12px;
  }
}


/* ===== Mobile Kecil (<= 360px) ===== */
@media (max-width: 360px) {
  .chat-header h3 {
    font-size: 0.9rem;
  }

  .chat-header p,
  .chat-header small {
    font-size: 0.65rem;
  }

  .bubble {
    font-size: 0.8rem;
  }

  .btn-option {
    padding: 8px;
    font-size: 0.8rem;
  }

  .btn-finish {
    font-size: 0.85rem;
  }
}
</style>