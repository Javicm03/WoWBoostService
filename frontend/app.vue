<script setup lang="ts">
import { Toaster } from 'vue-sonner'
import AppSidebar from '~/components/AppSidebar.vue'
import UiSkeleton from '~/components/ui/UiSkeleton.vue'

const route = useRoute()
const showRouteSkeleton = ref(true)
const skeletonPath = ref(route.path)
const minimumDisplayMs = 700
let hideTimer: ReturnType<typeof setTimeout> | undefined
const toasterStyle = {
  '--border-radius': '2px',
  '--normal-bg': '#171d17',
  '--normal-border': '#bd914b88',
  '--normal-text': '#e8e1d2',
  '--success-bg': '#17251a',
  '--success-border': '#64886b',
  '--success-text': '#c9e2c1',
  '--info-bg': '#172126',
  '--info-border': '#547e91',
  '--info-text': '#b8d5e0',
  '--warning-bg': '#292515',
  '--warning-border': '#d6b84f',
  '--warning-text': '#f0d36e',
  '--error-bg': '#281918',
  '--error-border': '#a94a42',
  '--error-text': '#f0b4a9',
}

const skeletonKind = computed(() => {
  if (skeletonPath.value === '/servicios') return 'services'
  if (skeletonPath.value === '/boosters') return 'boosters'
  if (skeletonPath.value === '/privacidad') return 'privacy'
  return 'home'
})

function showSkeletonFor(path: string) {
  skeletonPath.value = path
  showRouteSkeleton.value = true
  if (hideTimer) clearTimeout(hideTimer)
}

function hideSkeletonAfterMinimum() {
  hideTimer = setTimeout(() => {
    showRouteSkeleton.value = false
  }, minimumDisplayMs)
}

onMounted(() => {
  showSkeletonFor(route.path)
  hideSkeletonAfterMinimum()
})

watch(() => route.path, (path) => {
  showSkeletonFor(path)
  hideSkeletonAfterMinimum()
})

onBeforeUnmount(() => {
  if (hideTimer) clearTimeout(hideTimer)
})
</script>

<template>
  <NuxtPage />
  <AppSidebar />
  <Toaster position="bottom-left" theme="dark" rich-colors class="azeroth-toaster" :style="toasterStyle" />
  <Transition name="route-skeleton">
    <div v-if="showRouteSkeleton" class="route-skeleton-screen" role="status" aria-label="Cargando página">
      <div class="route-skeleton-page" :class="`route-skeleton-${skeletonKind}`">
        <main>
          <section class="route-skeleton-hero">
            <UiSkeleton class="route-skeleton-eyebrow" />
            <UiSkeleton class="route-skeleton-title" />
            <UiSkeleton class="route-skeleton-title route-skeleton-title-short" />
            <UiSkeleton class="route-skeleton-copy" />
            <UiSkeleton class="route-skeleton-copy route-skeleton-copy-short" />
            <UiSkeleton class="route-skeleton-action" />
          </section>

          <section v-if="skeletonKind === 'services'" class="route-skeleton-service-grid">
            <div v-for="item in 6" :key="item" class="route-skeleton-service-card">
              <UiSkeleton class="route-skeleton-service-image" />
              <UiSkeleton class="route-skeleton-card-title" />
              <UiSkeleton class="route-skeleton-card-copy" />
              <UiSkeleton class="route-skeleton-card-copy route-skeleton-card-copy-short" />
              <UiSkeleton class="route-skeleton-card-footer" />
            </div>
          </section>

          <section v-else-if="skeletonKind === 'boosters'" class="route-skeleton-booster-list">
            <div v-for="item in 2" :key="item" class="route-skeleton-booster-card">
              <UiSkeleton class="route-skeleton-booster-image" />
              <div><UiSkeleton class="route-skeleton-card-title" /><UiSkeleton class="route-skeleton-card-copy" /><UiSkeleton class="route-skeleton-card-copy" /><UiSkeleton class="route-skeleton-card-footer" /></div>
            </div>
          </section>

          <section v-else-if="skeletonKind === 'privacy'" class="route-skeleton-privacy">
            <UiSkeleton class="route-skeleton-privacy-aside" />
            <div class="route-skeleton-privacy-copy">
              <UiSkeleton class="route-skeleton-card-title" />
              <UiSkeleton v-for="item in 12" :key="item" class="route-skeleton-paragraph" />
            </div>
          </section>

          <section v-else class="route-skeleton-home-content">
            <div v-for="item in 3" :key="item" class="route-skeleton-home-row">
              <UiSkeleton class="route-skeleton-home-index" />
              <div><UiSkeleton class="route-skeleton-card-title" /><UiSkeleton class="route-skeleton-card-copy" /></div>
              <UiSkeleton class="route-skeleton-home-action" />
            </div>
          </section>
        </main>

        <footer class="route-skeleton-footer">
          <UiSkeleton class="route-skeleton-logo" />
          <UiSkeleton class="route-skeleton-footer-copy" />
          <UiSkeleton class="route-skeleton-footer-copy" />
        </footer>
      </div>
    </div>
  </Transition>
  <AgentChat />
</template>

<style scoped>
.route-skeleton-screen{position:fixed;z-index:80;inset:0;overflow:auto;background:#101613f7;backdrop-filter:blur(7px)}
.route-skeleton-page{width:min(1240px,calc(100% - 64px));min-height:100vh;margin:0 auto}
.route-skeleton-page :deep(.ui-skeleton){background:#ffffff18}
.route-skeleton-logo{width:68px;height:48px}
.route-skeleton-hero{min-height:420px;padding:70px 0 76px;display:flex;flex-direction:column;justify-content:center;align-items:flex-start}
.route-skeleton-eyebrow{width:126px;height:9px;margin-bottom:24px}
.route-skeleton-title{width:min(670px,80%);height:52px;margin-bottom:10px}
.route-skeleton-title-short{width:min(490px,65%)}
.route-skeleton-copy{width:min(510px,70%);height:12px;margin-top:8px}
.route-skeleton-copy-short{width:min(380px,55%)}
.route-skeleton-action{width:175px;height:40px;margin-top:24px;border-radius:2px}
.route-skeleton-service-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px;padding:20px 0 70px}
.route-skeleton-service-card{display:grid;gap:12px;padding:14px;border:1px solid #bd914b33;background:#171e18}
.route-skeleton-service-image{width:100%;aspect-ratio:16/9}
.route-skeleton-card-title{width:64%;height:22px;margin:6px 0}
.route-skeleton-card-copy{width:100%;height:10px}
.route-skeleton-card-copy-short{width:72%}
.route-skeleton-card-footer{width:40%;height:12px;margin-top:12px}
.route-skeleton-booster-list{display:grid;gap:24px;padding-bottom:70px}
.route-skeleton-booster-card{display:grid;grid-template-columns:.85fr 1.15fr;gap:40px;min-height:400px;padding:24px;border:1px solid #bd914b33;background:#171e18}
.route-skeleton-booster-image{width:100%;height:100%;min-height:350px}
.route-skeleton-booster-card>div{display:flex;flex-direction:column;justify-content:center;gap:14px}
.route-skeleton-booster-card .route-skeleton-card-title{height:48px}
.route-skeleton-privacy{display:grid;grid-template-columns:230px minmax(0,760px);gap:clamp(50px,9vw,130px);padding:30px 0 70px}
.route-skeleton-privacy-aside{height:150px}
.route-skeleton-privacy-copy{display:grid;grid-template-columns:1fr;gap:13px}
.route-skeleton-privacy-copy .route-skeleton-card-title{height:34px;margin-bottom:12px}
.route-skeleton-paragraph{width:100%;height:10px}
.route-skeleton-paragraph:nth-child(4n){width:76%;margin-bottom:13px}
.route-skeleton-home-content{padding-bottom:72px}
.route-skeleton-home-row{display:grid;grid-template-columns:80px 1fr 120px;gap:24px;align-items:center;padding:24px 10px;border-top:1px solid #bd914b33}
.route-skeleton-home-index,.route-skeleton-home-action{width:70px;height:12px}
.route-skeleton-home-row>div{display:grid;gap:10px}
.route-skeleton-home-row .route-skeleton-card-title{width:210px}
.route-skeleton-home-row .route-skeleton-card-copy{width:min(390px,80%)}
.route-skeleton-footer{min-height:80px;display:flex;align-items:center;justify-content:space-between;border-top:1px solid #bd914b33}
.route-skeleton-footer-copy{width:150px;height:9px}
.route-skeleton-enter-active,.route-skeleton-leave-active{transition:opacity .18s ease}
.route-skeleton-enter-from,.route-skeleton-leave-to{opacity:0}
@media(max-width:760px){
  .route-skeleton-page{width:calc(100% - 36px)}
  .route-skeleton-hero{min-height:330px;padding:55px 0}
  .route-skeleton-title{height:38px}
  .route-skeleton-service-grid{grid-template-columns:1fr;gap:14px}
  .route-skeleton-service-card{grid-template-columns:1fr 1fr}
  .route-skeleton-service-image{grid-column:1/-1}
  .route-skeleton-booster-card{grid-template-columns:1fr;gap:20px;padding:14px}
  .route-skeleton-booster-image{min-height:210px}
  .route-skeleton-privacy{grid-template-columns:1fr;gap:25px;padding-top:10px}
  .route-skeleton-privacy-aside{height:70px}
  .route-skeleton-home-row{grid-template-columns:34px 1fr;gap:12px;padding:18px 0}
  .route-skeleton-home-action{grid-column:2}
  .route-skeleton-footer{flex-wrap:wrap;gap:14px;padding:16px 0}
  .route-skeleton-footer-copy{width:120px}
}
@media(prefers-reduced-motion:reduce){
  .route-skeleton-screen :deep(.ui-skeleton){animation:none}
  .route-skeleton-enter-active,.route-skeleton-leave-active{transition:none}
}
</style>
