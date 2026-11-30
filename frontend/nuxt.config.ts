export default defineNuxtConfig({
  compatibilityDate: '2025-01-01',
  app: {
    head: {
      title: 'Azeroth Boosters | Servicios de WoW Forever',
      meta: [{ name: 'description', content: 'Encuentra acompañamiento y coaching para tus objetivos en WoW Forever.' }],
    },
  },
  devtools: { enabled: true },
  modules: ['@nuxtjs/tailwindcss'],
  css: ['~/assets/css/main.css'],
  runtimeConfig: {
    public: {
      apiBase: process.env.NUXT_PUBLIC_API_BASE || 'http://127.0.0.1:8000',
    },
  },
  typescript: { strict: true },
})
