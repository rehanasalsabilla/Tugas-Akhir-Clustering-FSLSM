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
/* GAYA CHATBOT MODERN */
.chatbot-container { display: flex; flex-direction: column; height: 90vh; max-width: 600px; margin: 20px auto; background: #fff; border-radius: 20px; box-shadow: 0 10px 40px rgba(0,0,0,0.1); overflow: hidden; border: 1px solid #eee; }
.chat-header { background: #6C63FF; color: white; padding: 15px 20px; display: flex; align-items: center; gap: 15px; }
.avatar { font-size: 2rem; background: rgba(255,255,255,0.2); width: 50px; height: 50px; display: flex; align-items: center; justify-content: center; border-radius: 50%; }
.chat-header h3 { margin: 0; font-size: 1.1rem; }
.chat-header p { margin: 0; font-size: 0.8rem; opacity: 0.9; }

.chat-body { flex: 1; padding: 20px; overflow-y: auto; display: flex; flex-direction: column; gap: 15px; background: #f9f9fc; }
.message { display: flex; }
.message.bot { justify-content: flex-start; }
.message.user { justify-content: flex-end; }
.bubble { max-width: 80%; padding: 12px 16px; border-radius: 15px; font-size: 0.95rem; line-height: 1.4; }
.message.bot .bubble { background: white; color: #333; border-bottom-left-radius: 2px; box-shadow: 0 2px 5px rgba(0,0,0,0.05); }
.message.user .bubble { background: #6C63FF; color: white; border-bottom-right-radius: 2px; }
.loading { font-style: italic; color: #888; background: none !important; box-shadow: none !important; padding: 0; }

.chat-footer { padding: 20px; background: white; border-top: 1px solid #eee; }
.options-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.btn-option { padding: 12px; border: 1px solid #6C63FF; background: white; color: #6C63FF; border-radius: 10px; cursor: pointer; font-weight: 600; transition: 0.2s; }
.btn-option:hover { background: #6C63FF; color: white; }
.btn-finish { width: 100%; padding: 15px; background: #2C3E50; color: white; border: none; border-radius: 10px; font-weight: bold; cursor: pointer; }

/* Responsive untuk HP */
@media (max-width: 480px) {
  .chatbot-container { height: 100vh; margin: 0; border-radius: 0; }
  .options-grid { grid-template-columns: 1fr; } 
}

.progress-wrapper {
  height: 6px;
  background: #eee;
  width: 100%;
}

.progress-bar {
  height: 100%;
  background: linear-gradient(90deg, #6C63FF, #8f88ff);
  transition: width 0.3s ease;
}
</style>