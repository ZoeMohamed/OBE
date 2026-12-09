import './assets/base.css'
import './assets/fonts.css'
import 'remixicon/fonts/remixicon.css'
import './assets/fonts.js'

import { createApp } from 'vue'
import { createPinia } from 'pinia'
import { useAuthStore } from '@/stores/auth'

import App from './App.vue'
import router from './router'

const app = createApp(App)
const pinia = createPinia()
app.use(pinia)
app.use(router)

// Attempt silent token refresh before mounting to ensure route guards evaluate accurate authentication state.
const auth = useAuthStore()
auth.checkAuth().finally(() => {
  app.mount('#app')
})
