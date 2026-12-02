<script setup lang="ts">
import { MotionConfig, animate } from 'motion-v'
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

function prefersReducedMotion() {
  return typeof window === 'undefined' || window.matchMedia('(prefers-reduced-motion: reduce)').matches
}

const pageTransition = {
  name: 'motion-page',
  mode: 'out-in' as const,
  css: false,
  onEnter(element: Element, done: () => void) {
    if (prefersReducedMotion()) {
      done()
      return
    }

    animate(element, { opacity: [0, 1], y: [12, 0] }, {
      duration: 0.28,
      delay: 0.53,
      ease: [0.22, 1, 0.36, 1],
      onComplete: done,
    })
  },
  onLeave(element: Element, done: () => void) {
    if (prefersReducedMotion()) {
      done()
      return
    }

    animate(element, { opacity: [1, 0], y: [0, -8] }, {
      duration: 0.16,
      ease: 'easeIn',
      onComplete: done,
    })
  },
}

const privacySkeletonSections = [
  { paragraphs: [{ desktop: 3, tablet: 5, mobile: 7 }, { desktop: 2, tablet: 2, mobile: 3 }] },
  {
    paragraphs: [{ desktop: 1, tablet: 2, mobile: 2 }, { desktop: 3, tablet: 4, mobile: 6 }, { desktop: 1, tablet: 2, mobile: 3 }],
    bullets: [{ desktop: 1, tablet: 2, mobile: 3 }, { desktop: 1, tablet: 2, mobile: 3 }, { desktop: 1, tablet: 1, mobile: 2 }],
  },
  { paragraphs: [{ desktop: 2, tablet: 4, mobile: 5 }, { desktop: 2, tablet: 3, mobile: 3 }] },
  { paragraphs: [{ desktop: 3, tablet: 4, mobile: 5 }, { desktop: 4, tablet: 7, mobile: 9 }, { desktop: 4, tablet: 6, mobile: 8 }, { desktop: 1, tablet: 2, mobile: 3 }] },
  { paragraphs: [{ desktop: 3, tablet: 4, mobile: 6 }, { desktop: 2, tablet: 4, mobile: 5 }] },
  { paragraphs: [{ desktop: 2, tablet: 3, mobile: 5 }, { desktop: 3, tablet: 4, mobile: 5 }] },
  { paragraphs: [{ desktop: 2, tablet: 3, mobile: 3 }, { desktop: 1, tablet: 1, mobile: 1 }] },
]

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
  <MotionConfig reducedMotion="user">
    <NuxtPage :transition="pageTransition" />
  </MotionConfig>
  <AppSidebar />
  <Toaster position="bottom-left" theme="dark" rich-colors class="azeroth-toaster" :style="toasterStyle" />
  <Transition name="route-skeleton">
    <div v-if="showRouteSkeleton" class="route-skeleton-screen" role="status" aria-label="Cargando página">
      <div class="route-skeleton-page" :class="`route-skeleton-${skeletonKind}`">
        <main>
          <section v-if="skeletonKind === 'home'" class="route-skeleton-home-hero">
            <div class="route-skeleton-home-hero-inner">
              <div class="route-skeleton-home-hero-content">
                <UiSkeleton class="route-skeleton-home-eyebrow" />
                <div class="route-skeleton-home-title">
                  <UiSkeleton />
                  <UiSkeleton />
                </div>
                <div class="route-skeleton-home-copy">
                  <UiSkeleton />
                  <UiSkeleton />
                  <UiSkeleton />
                </div>
                <div class="route-skeleton-home-actions">
                  <UiSkeleton class="route-skeleton-home-primary-action" />
                  <UiSkeleton class="route-skeleton-home-secondary-action" />
                </div>
              </div>

              <aside class="route-skeleton-home-aside">
                <UiSkeleton class="route-skeleton-home-folio" />
                <UiSkeleton class="route-skeleton-home-aside-rule" />
                <div class="route-skeleton-home-aside-title">
                  <UiSkeleton />
                  <UiSkeleton />
                </div>
                <UiSkeleton class="route-skeleton-home-aside-note" />
              </aside>

              <div class="route-skeleton-home-caption">
                <span />
                <UiSkeleton />
              </div>
            </div>
          </section>

          <section v-else-if="skeletonKind === 'boosters'" class="route-skeleton-boosters-hero">
            <div class="route-skeleton-boosters-hero-inner">
              <div class="route-skeleton-boosters-hero-content">
                <UiSkeleton class="route-skeleton-boosters-eyebrow" />
                <div class="route-skeleton-boosters-title">
                  <UiSkeleton />
                  <UiSkeleton />
                </div>
                <div class="route-skeleton-boosters-copy">
                  <UiSkeleton />
                  <UiSkeleton />
                </div>
                <UiSkeleton class="route-skeleton-boosters-link" />
              </div>

              <aside class="route-skeleton-roster-index">
                <UiSkeleton class="route-skeleton-roster-number" />
                <UiSkeleton class="route-skeleton-roster-rule" />
                <UiSkeleton class="route-skeleton-roster-label" />
                <UiSkeleton class="route-skeleton-roster-caption" />
              </aside>

              <div class="route-skeleton-boosters-caption">
                <span />
                <UiSkeleton />
              </div>
            </div>
          </section>

          <section v-else-if="skeletonKind === 'services'" class="route-skeleton-services-hero">
            <div class="route-skeleton-services-hero-inner">
              <div class="route-skeleton-services-hero-content">
                <div class="route-skeleton-services-eyebrow">
                  <span />
                  <UiSkeleton />
                  <UiSkeleton />
                </div>
                <div class="route-skeleton-services-title">
                  <UiSkeleton />
                  <UiSkeleton />
                  <UiSkeleton class="route-skeleton-services-title-mobile-line" />
                </div>
                <div class="route-skeleton-services-copy">
                  <UiSkeleton />
                  <UiSkeleton />
                  <UiSkeleton />
                </div>
                <div class="route-skeleton-services-link">
                  <UiSkeleton />
                  <UiSkeleton />
                </div>
              </div>

              <aside class="route-skeleton-catalog-index">
                <UiSkeleton />
                <UiSkeleton />
                <UiSkeleton />
              </aside>

              <div class="route-skeleton-services-caption">
                <span />
                <UiSkeleton />
              </div>
            </div>
          </section>

          <section v-else-if="skeletonKind === 'privacy'" class="route-skeleton-privacy-hero">
            <div class="route-skeleton-privacy-hero-inner">
              <UiSkeleton class="route-skeleton-privacy-eyebrow" />
              <div class="route-skeleton-privacy-title">
                <UiSkeleton />
                <UiSkeleton />
                <UiSkeleton class="route-skeleton-privacy-title-mobile-line" />
                <UiSkeleton class="route-skeleton-privacy-title-mobile-line" />
              </div>
              <div class="route-skeleton-privacy-hero-copy">
                <UiSkeleton />
                <UiSkeleton />
                <UiSkeleton class="route-skeleton-privacy-hero-copy-mobile-line" />
                <UiSkeleton class="route-skeleton-privacy-hero-copy-mobile-line" />
              </div>
            </div>
          </section>

          <section v-else class="route-skeleton-hero">
            <UiSkeleton class="route-skeleton-eyebrow" />
            <UiSkeleton class="route-skeleton-title" />
            <UiSkeleton class="route-skeleton-title route-skeleton-title-short" />
            <UiSkeleton class="route-skeleton-copy" />
            <UiSkeleton class="route-skeleton-copy route-skeleton-copy-short" />
            <UiSkeleton class="route-skeleton-action" />
          </section>

          <section v-if="skeletonKind === 'services'" class="route-skeleton-service-catalog">
            <div class="route-skeleton-catalog-heading">
              <div class="route-skeleton-catalog-title">
                <UiSkeleton class="route-skeleton-catalog-eyebrow" />
                <div>
                  <UiSkeleton />
                  <UiSkeleton />
                </div>
              </div>
              <div class="route-skeleton-catalog-intro">
                <UiSkeleton />
                <UiSkeleton />
                <UiSkeleton />
              </div>
            </div>

            <div class="route-skeleton-service-grid">
              <article v-for="item in 9" :key="item" class="route-skeleton-service-card">
                <UiSkeleton class="route-skeleton-service-image" />
                <div class="route-skeleton-service-card-content">
                  <UiSkeleton class="route-skeleton-card-title" />
                  <div class="route-skeleton-card-summary">
                    <UiSkeleton />
                    <UiSkeleton />
                    <UiSkeleton />
                  </div>
                </div>
                <div class="route-skeleton-service-details">
                  <UiSkeleton v-for="detail in 3" :key="detail" />
                </div>
                <UiSkeleton class="route-skeleton-card-footer" />
              </article>
            </div>
          </section>

          <section v-if="skeletonKind === 'services'" class="route-skeleton-catalog-cta">
            <UiSkeleton class="route-skeleton-cta-eyebrow" />
            <div class="route-skeleton-cta-title">
              <UiSkeleton />
              <UiSkeleton />
              <UiSkeleton class="route-skeleton-cta-title-mobile-line" />
              <UiSkeleton class="route-skeleton-cta-title-mobile-line-secondary" />
            </div>
            <UiSkeleton class="route-skeleton-cta-button" />
          </section>

          <section v-else-if="skeletonKind === 'boosters'" class="route-skeleton-booster-list">
            <div class="route-skeleton-team-heading">
              <div class="route-skeleton-team-title">
                <UiSkeleton class="route-skeleton-team-eyebrow" />
                <div>
                  <UiSkeleton />
                  <UiSkeleton />
                </div>
              </div>
              <UiSkeleton class="route-skeleton-roster-count" />
            </div>

            <div class="route-skeleton-filters">
              <div class="route-skeleton-search">
                <UiSkeleton class="route-skeleton-search-icon" />
                <UiSkeleton />
              </div>
              <div v-for="item in 3" :key="item" class="route-skeleton-filter">
                <UiSkeleton class="route-skeleton-filter-label" />
                <UiSkeleton class="route-skeleton-filter-value" />
              </div>
            </div>

            <div class="route-skeleton-booster-cards">
              <article v-for="item in 4" :key="item" class="route-skeleton-booster-card">
                <div class="route-skeleton-booster-image-wrap">
                  <UiSkeleton class="route-skeleton-booster-image" />
                  <div class="route-skeleton-faction-badge">
                    <UiSkeleton />
                    <UiSkeleton />
                  </div>
                </div>
                <div class="route-skeleton-booster-info">
                  <div class="route-skeleton-booster-details">
                    <UiSkeleton class="route-skeleton-booster-kicker" />
                    <UiSkeleton class="route-skeleton-booster-name" />
                    <UiSkeleton class="route-skeleton-booster-meta" />
                    <div class="route-skeleton-booster-description">
                      <UiSkeleton />
                      <UiSkeleton />
                      <UiSkeleton />
                    </div>
                    <UiSkeleton class="route-skeleton-expertise-heading" />
                    <div class="route-skeleton-strengths">
                      <UiSkeleton />
                      <UiSkeleton />
                      <UiSkeleton />
                    </div>
                    <div class="route-skeleton-profile-footer">
                      <UiSkeleton class="route-skeleton-availability" />
                      <UiSkeleton class="route-skeleton-profile-button" />
                    </div>
                  </div>
                </div>
              </article>
            </div>

            <div class="route-skeleton-pagination">
              <UiSkeleton class="route-skeleton-pagination-step" />
              <UiSkeleton class="route-skeleton-pagination-page" />
              <UiSkeleton class="route-skeleton-pagination-page" />
              <UiSkeleton class="route-skeleton-pagination-status" />
              <UiSkeleton class="route-skeleton-pagination-step" />
            </div>
            <UiSkeleton class="route-skeleton-roster-note" />
          </section>

          <template v-else-if="skeletonKind === 'privacy'">
            <section class="route-skeleton-privacy-layout">
              <aside class="route-skeleton-privacy-aside">
                <UiSkeleton class="route-skeleton-privacy-aside-label" />
                <div class="route-skeleton-privacy-aside-title">
                  <UiSkeleton />
                  <UiSkeleton />
                  <UiSkeleton class="route-skeleton-privacy-aside-title-tablet-line" />
                </div>
                <UiSkeleton class="route-skeleton-privacy-back-link" />
              </aside>

              <div class="route-skeleton-privacy-content">
                <div class="route-skeleton-privacy-notice">
                  <UiSkeleton class="route-skeleton-privacy-notice-icon" />
                  <div class="route-skeleton-privacy-notice-copy">
                    <UiSkeleton v-for="line in 4" :key="line" class="route-skeleton-privacy-notice-line" />
                  </div>
                </div>

                <div class="route-skeleton-privacy-sections">
                  <section v-for="(section, index) in privacySkeletonSections" :key="index" class="route-skeleton-privacy-section">
                    <UiSkeleton class="route-skeleton-privacy-number" />
                    <div class="route-skeleton-privacy-section-copy">
                      <UiSkeleton class="route-skeleton-privacy-heading" />
                      <template v-for="(paragraph, paragraphIndex) in section.paragraphs" :key="paragraphIndex">
                        <div
                          class="route-skeleton-privacy-paragraph"
                          :class="{ 'route-skeleton-privacy-paragraph-last': paragraphIndex === section.paragraphs.length - 1 }"
                        >
                          <div
                            v-for="(lineCount, variant) in paragraph"
                            :key="variant"
                            :class="`route-skeleton-privacy-lines route-skeleton-privacy-lines-${variant}`"
                          >
                            <UiSkeleton v-for="line in lineCount" :key="line" />
                          </div>
                        </div>
                        <div v-if="section.bullets && paragraphIndex === 0" class="route-skeleton-privacy-bullets">
                          <div v-for="(bullet, bulletIndex) in section.bullets" :key="bulletIndex" class="route-skeleton-privacy-bullet">
                            <UiSkeleton class="route-skeleton-privacy-bullet-marker" />
                            <div
                              v-for="(lineCount, variant) in bullet"
                              :key="variant"
                              :class="`route-skeleton-privacy-bullet-lines route-skeleton-privacy-lines-${variant}`"
                            >
                              <UiSkeleton v-for="line in lineCount" :key="line" />
                            </div>
                          </div>
                        </div>
                      </template>
                    </div>
                  </section>
                </div>
              </div>
            </section>

            <section class="route-skeleton-privacy-cta">
              <div>
                <UiSkeleton class="route-skeleton-privacy-cta-eyebrow" />
                <div class="route-skeleton-privacy-cta-title">
                  <UiSkeleton />
                  <UiSkeleton />
                </div>
              </div>
              <UiSkeleton class="route-skeleton-privacy-cta-button" />
            </section>
          </template>

          <section v-else-if="skeletonKind === 'home'" class="route-skeleton-home-services">
            <div class="route-skeleton-home-section-heading">
              <div class="route-skeleton-home-section-title">
                <UiSkeleton class="route-skeleton-home-section-eyebrow" />
                <div>
                  <UiSkeleton />
                  <UiSkeleton />
                </div>
              </div>
              <div class="route-skeleton-home-section-copy">
                <UiSkeleton />
                <UiSkeleton />
                <UiSkeleton />
              </div>
            </div>

            <div class="route-skeleton-home-service-list">
              <div v-for="item in 3" :key="item" class="route-skeleton-home-service">
                <div class="route-skeleton-home-service-copy">
                  <UiSkeleton class="route-skeleton-service-tag" />
                  <UiSkeleton class="route-skeleton-home-service-title" />
                  <UiSkeleton class="route-skeleton-home-service-description" />
                  <UiSkeleton class="route-skeleton-home-service-description route-skeleton-home-service-description-short" />
                </div>
                <UiSkeleton class="route-skeleton-home-service-action" />
              </div>
            </div>

            <div class="route-skeleton-home-carousel">
              <div class="route-skeleton-home-carousel-heading">
                <UiSkeleton class="route-skeleton-carousel-eyebrow" />
                <UiSkeleton class="route-skeleton-carousel-title" />
              </div>
              <div class="route-skeleton-carousel-cards">
                <div v-for="item in 3" :key="item" class="route-skeleton-carousel-card">
                  <UiSkeleton class="route-skeleton-carousel-image" />
                  <UiSkeleton class="route-skeleton-carousel-card-title" />
                  <UiSkeleton class="route-skeleton-carousel-copy" />
                  <UiSkeleton class="route-skeleton-carousel-copy route-skeleton-carousel-copy-short" />
                  <UiSkeleton class="route-skeleton-carousel-tags" />
                  <UiSkeleton class="route-skeleton-carousel-link" />
                </div>
              </div>
            </div>
          </section>

          <section v-if="skeletonKind === 'home'" class="route-skeleton-home-journey">
            <div class="route-skeleton-home-journey-inner">
              <div class="route-skeleton-journey-copy">
                <UiSkeleton class="route-skeleton-journey-eyebrow" />
                <div class="route-skeleton-journey-title">
                  <UiSkeleton />
                  <UiSkeleton />
                </div>
                <UiSkeleton class="route-skeleton-journey-description" />
                <UiSkeleton class="route-skeleton-journey-description route-skeleton-journey-description-short" />
                <UiSkeleton class="route-skeleton-journey-action" />
              </div>
              <div class="route-skeleton-journey-steps">
                <div v-for="item in 3" :key="item" class="route-skeleton-journey-step">
                  <UiSkeleton class="route-skeleton-step-number" />
                  <div>
                    <UiSkeleton class="route-skeleton-step-title" />
                    <UiSkeleton class="route-skeleton-step-copy" />
                  </div>
                  <UiSkeleton class="route-skeleton-step-icon" />
                </div>
              </div>
            </div>
          </section>

          <section v-if="skeletonKind === 'home'" class="route-skeleton-home-trust">
            <div class="route-skeleton-home-trust-inner">
              <div class="route-skeleton-trust-title">
                <UiSkeleton class="route-skeleton-trust-eyebrow" />
                <div>
                  <UiSkeleton />
                  <UiSkeleton />
                </div>
              </div>
              <div class="route-skeleton-trust-copy">
                <UiSkeleton />
                <UiSkeleton />
                <UiSkeleton />
              </div>
              <div class="route-skeleton-trust-list">
                <UiSkeleton v-for="item in 3" :key="item" />
              </div>
            </div>
          </section>

          <section v-if="skeletonKind === 'home'" class="route-skeleton-home-final">
            <UiSkeleton class="route-skeleton-final-eyebrow" />
            <div class="route-skeleton-final-title">
              <UiSkeleton />
              <UiSkeleton />
            </div>
            <UiSkeleton class="route-skeleton-final-action" />
          </section>
        </main>

        <footer class="route-skeleton-footer">
          <UiSkeleton class="route-skeleton-logo" />
          <UiSkeleton class="route-skeleton-footer-copy" />
          <UiSkeleton class="route-skeleton-footer-copy" />
          <UiSkeleton class="route-skeleton-footer-copy route-skeleton-footer-copy-short" />
        </footer>
      </div>
    </div>
  </Transition>
  <AgentChat />
</template>

<style scoped>
.route-skeleton-screen{position:fixed;z-index:80;inset:0;overflow:auto;overflow-x:hidden;container-type:inline-size;scrollbar-width:none;background:#101613f7;backdrop-filter:blur(7px)}
.route-skeleton-screen::-webkit-scrollbar{display:none}
.route-skeleton-page{width:min(1240px,calc(100% - 64px));min-height:100vh;margin:0 auto}
.route-skeleton-page.route-skeleton-home,.route-skeleton-page.route-skeleton-boosters,.route-skeleton-page.route-skeleton-privacy{width:100cqw}
.route-skeleton-page.route-skeleton-services{width:100cqw}
.route-skeleton-home-services,.route-skeleton-home-final,.route-skeleton-booster-list,.route-skeleton-footer{width:min(1240px,calc(100% - 64px));margin-left:auto;margin-right:auto}
.route-skeleton-service-catalog,.route-skeleton-catalog-cta,.route-skeleton-services .route-skeleton-footer{width:100%;max-width:640px;margin-left:auto;margin-right:auto}
@media(min-width:768px){
  .route-skeleton-service-catalog,.route-skeleton-catalog-cta,.route-skeleton-services .route-skeleton-footer{max-width:768px}
}
@media(min-width:1024px){
  .route-skeleton-service-catalog,.route-skeleton-catalog-cta,.route-skeleton-services .route-skeleton-footer{max-width:1024px}
}
@media(min-width:1280px){
  .route-skeleton-service-catalog,.route-skeleton-catalog-cta,.route-skeleton-services .route-skeleton-footer{max-width:1280px}
}
.route-skeleton-page :deep(.ui-skeleton){background:#ffffff18}
.route-skeleton-logo{width:68px;height:48px}
.route-skeleton-home-hero{min-height:min(720px,100svh);display:flex;align-items:center;background:#111713}
.route-skeleton-home-hero-inner{position:relative;width:min(1240px,calc(100% - 64px));min-height:min(720px,100svh);margin:0 auto;display:flex;align-items:center}
.route-skeleton-home-hero-content{width:min(850px,69vw);padding:72px 0 115px}
.route-skeleton-home-eyebrow{width:140px;height:10px}
.route-skeleton-home-title{display:grid;gap:7px;margin:27px 0 20px}
.route-skeleton-home-title :deep(.ui-skeleton){height:clamp(56px,7.4vw,98px)}
.route-skeleton-home-title :deep(.ui-skeleton:first-child){width:84%}
.route-skeleton-home-title :deep(.ui-skeleton:last-child){width:67%}
.route-skeleton-home-copy{display:grid;gap:12px;width:min(510px,100%)}
.route-skeleton-home-copy :deep(.ui-skeleton){height:10px}
.route-skeleton-home-copy :deep(.ui-skeleton:last-child){width:72%}
.route-skeleton-home-actions{display:flex;align-items:center;gap:28px;margin-top:30px}
.route-skeleton-home-primary-action{width:204px;height:42px}
.route-skeleton-home-secondary-action{width:143px;height:12px}
.route-skeleton-home-aside{position:absolute;top:28%;right:0;width:220px;padding:16px 0 16px 22px;border-left:1px solid #d0a8618c}
.route-skeleton-home-folio{width:30px;height:13px}
.route-skeleton-home-aside-rule{width:35px;height:1px;margin:25px 0}
.route-skeleton-home-aside-title{display:grid;gap:5px}
.route-skeleton-home-aside-title :deep(.ui-skeleton){width:175px;height:22px}
.route-skeleton-home-aside-title :deep(.ui-skeleton:last-child){width:137px}
.route-skeleton-home-aside-note{width:185px;height:8px;margin-top:20px}
.route-skeleton-home-caption{position:absolute;right:0;bottom:30px;display:flex;align-items:center;gap:11px}
.route-skeleton-home-caption span,.route-skeleton-boosters-caption span{width:28px;height:1px;background:#bd914b}
.route-skeleton-home-caption :deep(.ui-skeleton){width:166px;height:8px}
.route-skeleton-boosters-hero{position:relative;min-height:490px;display:flex;align-items:center;background:#111713}
.route-skeleton-boosters-hero-inner{position:relative;width:min(1240px,calc(100% - 64px));min-height:490px;margin:0 auto;display:flex;align-items:center}
.route-skeleton-boosters-hero-content{width:min(720px,100%);padding:88px 0 112px}
.route-skeleton-boosters-eyebrow{width:158px;height:9px}
.route-skeleton-boosters-title{display:grid;gap:4px;margin:26px 0 17px}
.route-skeleton-boosters-title :deep(.ui-skeleton){height:clamp(55px,8vw,95px)}
.route-skeleton-boosters-title :deep(.ui-skeleton:first-child){width:83%}
.route-skeleton-boosters-title :deep(.ui-skeleton:last-child){width:59%}
.route-skeleton-boosters-copy{display:grid;gap:10px;width:min(460px,100%)}
.route-skeleton-boosters-copy :deep(.ui-skeleton){height:12px}
.route-skeleton-boosters-copy :deep(.ui-skeleton:last-child){width:78%}
.route-skeleton-boosters-link{width:154px;height:11px;margin-top:18px}
.route-skeleton-roster-index{position:absolute;top:31%;right:0;width:190px;padding-left:18px;border-left:1px solid #c29a5c88}
.route-skeleton-roster-number{width:42px;height:39px}
.route-skeleton-roster-rule{width:28px;height:1px;margin:11px 0}
.route-skeleton-roster-label{width:74px;height:8px}
.route-skeleton-roster-caption{width:152px;height:8px;margin-top:6px}
.route-skeleton-boosters-caption{position:absolute;right:0;bottom:26px;display:flex;align-items:center;gap:11px}
.route-skeleton-boosters-caption :deep(.ui-skeleton){width:153px;height:8px}
.route-skeleton-services-hero{position:relative;min-height:440px;display:flex;align-items:center;background:#111713}
.route-skeleton-services-hero-inner{position:relative;width:min(1240px,calc(100% - 64px));margin:0 auto;padding:74px 0 93px}
.route-skeleton-services-hero-content{width:min(870px,100%)}
.route-skeleton-services-eyebrow{display:flex;align-items:center;gap:12px}
.route-skeleton-services-eyebrow span{width:30px;height:1px;background:#bd914b}
.route-skeleton-services-eyebrow :deep(.ui-skeleton:nth-child(2)){width:126px;height:9px}
.route-skeleton-services-eyebrow :deep(.ui-skeleton:last-child){width:34px;height:1px}
.route-skeleton-services-title{display:grid;gap:4px;margin:22px 0 16px}
.route-skeleton-services-title :deep(.ui-skeleton){height:clamp(49px,6.7vw,80px)}
.route-skeleton-services-title :deep(.ui-skeleton:first-child){width:62%}
.route-skeleton-services-title :deep(.ui-skeleton:nth-child(2)){width:100%}
.route-skeleton-services-title-mobile-line{display:none}
.route-skeleton-services-copy{display:grid;gap:15px;width:min(540px,100%)}
.route-skeleton-services-copy :deep(.ui-skeleton){height:10px}
.route-skeleton-services-copy :deep(.ui-skeleton:nth-child(2)){width:94%}
.route-skeleton-services-copy :deep(.ui-skeleton:last-child){width:78%}
.route-skeleton-services-link{display:flex;align-items:center;gap:9px;margin-top:13px}
.route-skeleton-services-link :deep(.ui-skeleton:first-child){width:154px;height:10px}
.route-skeleton-services-link :deep(.ui-skeleton:last-child){width:15px;height:1px}
.route-skeleton-catalog-index{position:absolute;top:28%;right:0;width:190px;padding:14px 0 14px 18px;border-left:1px solid #c29a5c88}
.route-skeleton-catalog-index :deep(.ui-skeleton){width:150px;height:15px}
.route-skeleton-catalog-index :deep(.ui-skeleton:first-child){width:118px}
.route-skeleton-catalog-index :deep(.ui-skeleton:last-child){width:82px;margin-top:5px}
.route-skeleton-services-caption{position:absolute;right:0;bottom:24px;display:flex;align-items:center;gap:11px}
.route-skeleton-services-caption span{width:28px;height:1px;background:#bd914b}
.route-skeleton-services-caption :deep(.ui-skeleton){width:222px;height:8px}
.route-skeleton-hero{min-height:420px;padding:70px 0 76px;display:flex;flex-direction:column;justify-content:center;align-items:flex-start}
.route-skeleton-eyebrow{width:126px;height:9px;margin-bottom:24px}
.route-skeleton-title{width:min(670px,80%);height:52px;margin-bottom:10px}
.route-skeleton-title-short{width:min(490px,65%)}
.route-skeleton-copy{width:min(510px,70%);height:12px;margin-top:8px}
.route-skeleton-copy-short{width:min(380px,55%)}
.route-skeleton-action{width:175px;height:40px;margin-top:24px;border-radius:2px}
.route-skeleton-service-catalog{padding:85px 0 25px}
.route-skeleton-catalog-heading{display:grid;grid-template-columns:1fr 1fr;align-items:end;gap:48px;margin-bottom:42px}
.route-skeleton-catalog-title>div{display:grid;gap:5px;margin-top:14px}
.route-skeleton-catalog-eyebrow{width:132px;height:9px}
.route-skeleton-catalog-title>div :deep(.ui-skeleton){width:260px;max-width:100%;height:clamp(38px,4.14vw,57px)}
.route-skeleton-catalog-title>div :deep(.ui-skeleton:last-child){width:145px}
.route-skeleton-catalog-intro{display:grid;gap:13px;justify-self:end;width:min(450px,100%);padding-bottom:3px}
.route-skeleton-catalog-intro :deep(.ui-skeleton){width:100%;height:10px}
.route-skeleton-catalog-intro :deep(.ui-skeleton:last-child){width:76%}
.route-skeleton-service-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px}
.route-skeleton-service-card{min-width:0;min-height:462px;display:flex;flex-direction:column;padding:14px;border:1px solid #b48c4f55;background:#171e18}
@media(min-width:1001px){
  .route-skeleton-service-card:nth-child(-n+3){min-height:481px}
}
.route-skeleton-service-image{width:100%;aspect-ratio:16/9}
.route-skeleton-service-card-content{display:grid;gap:6px;padding:14px 2px 10px}
.route-skeleton-card-title{width:74%;height:24px}
.route-skeleton-card-summary{display:grid;gap:5px}
.route-skeleton-card-summary :deep(.ui-skeleton){width:100%;height:8px}
.route-skeleton-card-summary :deep(.ui-skeleton:nth-child(2)){width:94%}
.route-skeleton-card-summary :deep(.ui-skeleton:last-child){width:76%}
.route-skeleton-service-details{display:grid;gap:8px;margin:auto 0 0;padding:12px 2px 16px}
.route-skeleton-service-details :deep(.ui-skeleton){width:73%;height:8px}
.route-skeleton-service-details :deep(.ui-skeleton:nth-child(2)){width:46%}
.route-skeleton-service-details :deep(.ui-skeleton:last-child){width:66%}
.route-skeleton-card-footer{width:82px;height:9px;margin:0 0 3px}
.route-skeleton-catalog-cta{display:grid;grid-template-columns:1fr auto;align-items:end;gap:35px;margin-top:48px;padding:71px 0 88px;border-top:1px solid #b48c4f33}
.route-skeleton-cta-eyebrow{grid-column:1/-1;width:218px;height:16px}
.route-skeleton-cta-title{display:grid;gap:0;margin-top:-20px}
.route-skeleton-cta-title :deep(.ui-skeleton){width:min(450px,100%);height:clamp(41.8px,4.14vw,63.4px)}
.route-skeleton-cta-title :deep(.ui-skeleton:last-child){width:min(390px,88%)}
.route-skeleton-cta-title-mobile-line{display:none}
.route-skeleton-cta-title-mobile-line-secondary{display:none}
.route-skeleton-cta-button{grid-column:2;grid-row:2;width:184px;height:38px;margin-bottom:4px}
.route-skeleton-booster-list{padding:83px 0 96px}
.route-skeleton-team-heading{display:flex;align-items:flex-end;justify-content:space-between;gap:24px;margin-bottom:31px}
.route-skeleton-team-title>div{display:grid;gap:5px;margin-top:14px}
.route-skeleton-team-eyebrow{width:128px;height:9px}
.route-skeleton-team-title>div :deep(.ui-skeleton){width:360px;max-width:100%;height:clamp(36px,4vw,58px)}
.route-skeleton-team-title>div :deep(.ui-skeleton:last-child){width:205px}
.route-skeleton-roster-count{width:126px;height:9px;margin-bottom:7px;border-radius:0!important}
.route-skeleton-filters{display:grid;grid-template-columns:minmax(220px,1.5fr) repeat(3,minmax(130px,1fr));gap:12px;margin:0 0 24px;padding:16px;border:1px solid #bd914b44;background:#141a15}
.route-skeleton-search,.route-skeleton-filter{min-width:0;height:44px;border:1px solid #bd914b44;background:#101612}
.route-skeleton-search{display:flex;align-items:center;gap:10px;padding:0 12px}
.route-skeleton-search-icon{width:17px;height:17px;flex:none}
.route-skeleton-search> :deep(.ui-skeleton:last-child){width:58%;height:9px}
.route-skeleton-filter{display:grid;align-content:center;gap:5px;padding:5px 10px}
.route-skeleton-filter-label{width:40px;height:7px}
.route-skeleton-filter-value{width:78%;height:9px}
.route-skeleton-booster-cards{display:grid;gap:28px}
.route-skeleton-booster-card{display:grid;grid-template-columns:minmax(300px,.85fr) 1.15fr;gap:0;min-height:490px;overflow:hidden;border-top:1px solid #bd914b66;border-bottom:1px solid #bd914b66;background:#151b16}
.route-skeleton-booster-image-wrap{position:relative;min-height:490px;overflow:hidden;background:#151a17}
.route-skeleton-booster-image{position:absolute;inset:0;width:100%;height:100%;border-radius:0;background:#ffffff0b}
.route-skeleton-faction-badge{position:absolute;left:20px;bottom:18px;display:flex;align-items:center;gap:7px;padding:7px 0;border-bottom:1px solid #d0a568}
.route-skeleton-faction-badge :deep(.ui-skeleton:first-child){width:22px;height:22px;border-radius:50%}
.route-skeleton-faction-badge :deep(.ui-skeleton:last-child){width:72px;height:7px}
.route-skeleton-booster-info{min-width:0;padding:clamp(26px,5vw,63px);display:flex;flex-direction:column;justify-content:center}
.route-skeleton-booster-details{display:grid;gap:14px;min-height:440px;align-content:center}
.route-skeleton-booster-kicker{width:82px;height:9px}
.route-skeleton-booster-name{width:min(72%,260px);height:58px;margin-top:1px}
.route-skeleton-booster-meta{width:170px;height:12px}
.route-skeleton-booster-description{display:grid;gap:9px}
.route-skeleton-booster-description :deep(.ui-skeleton){width:100%;height:9px}
.route-skeleton-booster-description :deep(.ui-skeleton:nth-child(2)){width:92%}
.route-skeleton-booster-description :deep(.ui-skeleton:nth-child(3)){width:76%}
.route-skeleton-expertise-heading{width:136px;height:10px;margin-top:8px}
.route-skeleton-strengths{display:grid;grid-template-columns:1fr 1fr;gap:11px 20px}
.route-skeleton-strengths :deep(.ui-skeleton){width:90%;height:10px}
.route-skeleton-profile-footer{display:flex;align-items:center;justify-content:space-between;gap:14px;margin-top:12px;padding-top:18px;border-top:1px solid #ffffff20}
.route-skeleton-availability{width:130px;height:10px}
.route-skeleton-profile-button{width:138px;height:38px;border-radius:2px}
.route-skeleton-booster-card:nth-child(1){border-color:#d6b84f;background:#292515}
.route-skeleton-booster-card:nth-child(1) .route-skeleton-booster-info{background:linear-gradient(135deg,#292515,#3a321b)}
.route-skeleton-booster-card:nth-child(1) .route-skeleton-booster-details :deep(.ui-skeleton){background:#e4c34d24}
.route-skeleton-booster-card:nth-child(2){border-color:#a94a4266;background:#241817}
.route-skeleton-booster-card:nth-child(2) .route-skeleton-booster-info{background:linear-gradient(135deg,#241817,#301a19)}
.route-skeleton-booster-card:nth-child(2) .route-skeleton-booster-details :deep(.ui-skeleton){background:#d66b5c24}
.route-skeleton-booster-card:nth-child(3){border-color:#64886b;background:#142319}
.route-skeleton-booster-card:nth-child(3) .route-skeleton-booster-info{background:linear-gradient(135deg,#142319,#1b3021)}
.route-skeleton-booster-card:nth-child(3) .route-skeleton-booster-details :deep(.ui-skeleton){background:#91b48a24}
.route-skeleton-booster-card:nth-child(4){border-color:#d6d0c3;background:#f0eee6}
.route-skeleton-booster-card:nth-child(4) .route-skeleton-booster-info{background:linear-gradient(135deg,#f5f3eb,#e9e5d9)}
.route-skeleton-booster-card:nth-child(4) .route-skeleton-booster-details :deep(.ui-skeleton){background:#a7a39555}
.route-skeleton-booster-card:nth-child(4) .route-skeleton-booster-image-wrap{background:#e0ded5}
.route-skeleton-pagination{display:flex;align-items:center;justify-content:center;gap:8px;margin:28px 0 12px}
.route-skeleton-pagination-step{width:88px;height:38px}
.route-skeleton-pagination-page{width:38px;height:38px}
.route-skeleton-pagination-status{width:90px;height:8px;margin:0 6px}
.route-skeleton-roster-note{width:min(360px,90%);height:9px;margin:16px 4px 0}
.route-skeleton-privacy-hero{border-bottom:1px solid #b48c4f33;background:#111713}
.route-skeleton-privacy-hero-inner{width:min(1240px,calc(100% - 64px));margin:0 auto;padding:88px 0 92px}
.route-skeleton-privacy-eyebrow{width:178px;height:16px}
.route-skeleton-privacy-title{display:grid;gap:0;margin:24px 0 18px}
.route-skeleton-privacy-title :deep(.ui-skeleton){width:82%;height:clamp(50.1px,6.09vw,90.5px)}
.route-skeleton-privacy-title :deep(.ui-skeleton:nth-child(2)){width:72%}
.route-skeleton-privacy-title-mobile-line{display:none}
.route-skeleton-privacy-hero-copy{display:grid;gap:18px;width:min(560px,100%);padding-bottom:18px}
.route-skeleton-privacy-hero-copy :deep(.ui-skeleton){height:8px}
.route-skeleton-privacy-hero-copy :deep(.ui-skeleton:nth-child(2)){width:84%}
.route-skeleton-privacy-hero-copy-mobile-line{display:none}
.route-skeleton-privacy-layout{display:grid;grid-template-columns:230px minmax(0,760px);gap:clamp(50px,9vw,130px);width:min(1240px,calc(100% - 64px));margin:0 auto;padding:88px 0 75px}
.route-skeleton-privacy-aside{align-self:start;border-left:1px solid #bd914b;padding:5px 0 34px 17px}
.route-skeleton-privacy-aside-label{width:93px;height:15px}
.route-skeleton-privacy-aside-title{display:grid;gap:0;margin:17px 0 28px}
.route-skeleton-privacy-aside-title :deep(.ui-skeleton){width:145px;height:24.36px}
.route-skeleton-privacy-aside-title :deep(.ui-skeleton:nth-child(2)){width:116px}
.route-skeleton-privacy-aside-title-tablet-line{display:none}
.route-skeleton-privacy-aside-title :deep(.ui-skeleton:nth-child(3)){width:88px}
.route-skeleton-privacy-back-link{width:125px;height:9px}
.route-skeleton-privacy-content{min-width:0}
.route-skeleton-privacy-notice{display:flex;align-items:flex-start;gap:13px;margin-bottom:46px;padding:17px 18px;border:1px solid #bd914b77;background:#1b241d}
.route-skeleton-privacy-notice-icon{flex:none;width:20px;height:20px}
.route-skeleton-privacy-notice-copy{display:grid;grid-template-rows:repeat(2,8px);align-content:space-between;flex:1;min-width:0;min-height:49px}
.route-skeleton-privacy-notice-line{width:100%;height:8px}
.route-skeleton-privacy-notice-line:nth-child(n+3){display:none}
.route-skeleton-privacy-notice-line:last-child{width:84%}
.route-skeleton-privacy-section{display:grid;grid-template-columns:42px minmax(0,1fr);gap:18px;padding:31px 0;border-top:1px solid #b48c4f44}
.route-skeleton-privacy-number{width:18px;height:10px;margin-top:3px}
.route-skeleton-privacy-section-copy{min-width:0}
.route-skeleton-privacy-heading{display:flex;align-items:center;width:100%;height:41px;margin-bottom:12px}
.route-skeleton-privacy-heading :deep(.ui-skeleton){width:min(460px,82%);height:18px}
.route-skeleton-privacy-paragraph{margin-bottom:12px}
.route-skeleton-privacy-paragraph-last{margin-bottom:0}
.route-skeleton-privacy-lines{display:grid;gap:16.36px;padding-bottom:16.36px}
.route-skeleton-privacy-lines :deep(.ui-skeleton),.route-skeleton-privacy-bullet-lines :deep(.ui-skeleton){width:100%;height:8px}
.route-skeleton-privacy-lines :deep(.ui-skeleton:nth-child(2)){width:94%}
.route-skeleton-privacy-lines :deep(.ui-skeleton:last-child){width:76%}
.route-skeleton-privacy-lines-tablet,.route-skeleton-privacy-lines-mobile,.route-skeleton-privacy-bullet-lines-tablet,.route-skeleton-privacy-bullet-lines-mobile{display:none}
.route-skeleton-privacy-bullets{display:grid;align-content:space-between;gap:9px;min-height:105px;margin-bottom:14px;padding-left:19px}
.route-skeleton-privacy-bullet{display:flex;align-items:flex-start;gap:7px}
.route-skeleton-privacy-bullet-marker{flex:none;width:4px;height:4px;margin-top:4px;border-radius:50%}
.route-skeleton-privacy-bullet-lines{display:grid;flex:1;gap:7px;min-width:0}
.route-skeleton-privacy-cta{display:flex;align-items:flex-end;justify-content:space-between;gap:30px;width:min(1240px,calc(100% - 64px));margin:0 auto;padding:70px 0 85px;border-top:1px solid #b48c4f33}
.route-skeleton-privacy-cta-eyebrow{width:190px;height:16px}
.route-skeleton-privacy-cta-title{display:grid;gap:0;margin-top:15px}
.route-skeleton-privacy-cta-title :deep(.ui-skeleton){width:min(430px,100%);height:clamp(38.9px,4.23vw,61.9px)}
.route-skeleton-privacy-cta-title :deep(.ui-skeleton:last-child){width:min(340px,88%)}
.route-skeleton-privacy-cta-button{width:188px;height:40px;margin-bottom:4px}
@media(min-width:901px){
  .route-skeleton-privacy-section:nth-child(1),
  .route-skeleton-privacy-section:nth-child(4),
  .route-skeleton-privacy-section:nth-child(5),
  .route-skeleton-privacy-section:nth-child(6){padding:30.5px 0}
  .route-skeleton-privacy-section:nth-child(2) .route-skeleton-privacy-bullets{margin-bottom:13px}
  .route-skeleton-privacy-section:nth-child(2) .route-skeleton-privacy-bullet{height:8px}
}
.route-skeleton-home-services{padding:105px 0 110px}
.route-skeleton-home-section-heading{display:grid;grid-template-columns:1.1fr .9fr;align-items:end;gap:40px;margin-bottom:42px}
.route-skeleton-home-section-title>div{display:grid;gap:5px;margin-top:18px}
.route-skeleton-home-section-eyebrow{width:150px;height:9px}
.route-skeleton-home-section-title>div :deep(.ui-skeleton){width:80%;height:clamp(42px,5vw,70px)}
.route-skeleton-home-section-title>div :deep(.ui-skeleton:last-child){width:57%}
.route-skeleton-home-section-copy{display:grid;gap:12px;padding-bottom:3px}
.route-skeleton-home-section-copy :deep(.ui-skeleton){width:100%;height:10px}
.route-skeleton-home-section-copy :deep(.ui-skeleton:last-child){width:75%}
.route-skeleton-home-service-list{border-top:1px solid #b48c4f55}
.route-skeleton-home-service{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:28px;align-items:center;padding:25px 10px;border-bottom:1px solid #b48c4f44}
.route-skeleton-home-service-copy{display:grid;gap:8px}
.route-skeleton-service-tag{width:110px;height:7px}
.route-skeleton-home-service-title{width:230px;max-width:70%;height:24px}
.route-skeleton-home-service-description{width:min(520px,100%);height:9px}
.route-skeleton-home-service-description-short{width:min(385px,76%)}
.route-skeleton-home-service-action{width:72px;height:34px}
.route-skeleton-home-carousel{margin-top:42px}
.route-skeleton-home-carousel-heading{display:grid;gap:10px;margin-bottom:20px}
.route-skeleton-carousel-eyebrow{width:155px;height:8px}
.route-skeleton-carousel-title{width:min(390px,80%);height:34px}
.route-skeleton-carousel-cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
.route-skeleton-carousel-card{display:grid;gap:10px;padding:11px;border:1px solid #b48c4f55;border-radius:4px;background:linear-gradient(155deg,#1b231d,#151b17)}
.route-skeleton-carousel-image{width:100%;aspect-ratio:16/9;border-radius:2px}
.route-skeleton-carousel-card-title{width:70%;height:22px;margin:4px 2px 0}
.route-skeleton-carousel-copy{width:100%;height:8px;margin:0 2px}
.route-skeleton-carousel-copy-short{width:78%}
.route-skeleton-carousel-tags{width:78%;height:22px;margin:10px 2px 2px}
.route-skeleton-carousel-link{width:45%;height:9px;margin:2px 2px 0;padding-top:9px;border-top:1px solid #b48c4f33}
.route-skeleton-home-journey{background:#19211a;border-top:1px solid #b48c4f38;border-bottom:1px solid #b48c4f38}
.route-skeleton-home-journey-inner{width:min(1240px,calc(100% - 64px));margin:0 auto;padding:91px 0 95px;display:grid;grid-template-columns:.9fr 1.1fr;gap:clamp(50px,9vw,130px);align-items:center}
.route-skeleton-journey-copy{display:grid;gap:12px}
.route-skeleton-journey-eyebrow{width:142px;height:8px}
.route-skeleton-journey-title{display:grid;gap:5px;margin:6px 0 7px}
.route-skeleton-journey-title :deep(.ui-skeleton){width:80%;height:clamp(42px,5vw,70px)}
.route-skeleton-journey-title :deep(.ui-skeleton:last-child){width:66%}
.route-skeleton-journey-description{width:min(390px,100%);height:10px}
.route-skeleton-journey-description-short{width:75%}
.route-skeleton-journey-action{width:180px;height:38px;margin-top:13px}
.route-skeleton-journey-steps{border-top:1px solid #c7a26555}
.route-skeleton-journey-step{display:grid;grid-template-columns:44px 1fr 20px;gap:16px;align-items:center;padding:20px 4px;border-bottom:1px solid #c7a26544}
.route-skeleton-step-number{width:22px;height:17px}
.route-skeleton-journey-step>div{display:grid;gap:7px}
.route-skeleton-step-title{width:220px;max-width:80%;height:18px}
.route-skeleton-step-copy{width:300px;max-width:95%;height:8px}
.route-skeleton-step-icon{width:17px;height:17px;border-radius:50%}
.route-skeleton-home-trust{padding:82px 0;background:#c4a16a}
.route-skeleton-home-trust-inner{width:min(1240px,calc(100% - 64px));margin:0 auto;display:grid;grid-template-columns:.9fr 1.1fr .8fr;gap:54px;align-items:center}
.route-skeleton-trust-title{display:grid;gap:16px}
.route-skeleton-trust-eyebrow{width:130px;height:8px}
.route-skeleton-trust-title>div{display:grid;gap:5px}
.route-skeleton-trust-title>div :deep(.ui-skeleton){width:90%;height:clamp(39px,4vw,58px);background:#42453855}
.route-skeleton-trust-title>div :deep(.ui-skeleton:last-child){width:80%}
.route-skeleton-trust-copy{display:grid;gap:12px}
.route-skeleton-trust-copy :deep(.ui-skeleton){width:100%;height:10px;background:#42453844}
.route-skeleton-trust-copy :deep(.ui-skeleton:last-child){width:80%}
.route-skeleton-trust-list{display:grid;gap:13px}
.route-skeleton-trust-list :deep(.ui-skeleton){width:85%;height:10px;background:#42453855}
.route-skeleton-home-final{display:flex;align-items:center;flex-direction:column;padding:96px 0 100px;text-align:center}
.route-skeleton-final-eyebrow{width:200px;height:8px}
.route-skeleton-final-title{display:grid;justify-items:center;gap:6px;margin:17px 0 25px}
.route-skeleton-final-title :deep(.ui-skeleton){width:min(480px,80vw);height:clamp(40px,5vw,66px)}
.route-skeleton-final-title :deep(.ui-skeleton:last-child){width:min(410px,72vw)}
.route-skeleton-final-action{width:140px;height:40px}
.route-skeleton-footer{min-height:80px;display:flex;align-items:center;justify-content:space-between;gap:20px;padding:20px 0 24px;border-top:1px solid #bd914b33}
.route-skeleton-footer-copy{width:150px;height:9px}
.route-skeleton-footer-copy-short{width:90px}
.route-skeleton-enter-active,.route-skeleton-leave-active{transition:opacity .18s ease}
.route-skeleton-enter-from,.route-skeleton-leave-to{opacity:0}
@media(max-width:1000px){
  .route-skeleton-service-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
  .route-skeleton-service-card{min-height:442px}
}
@media(min-width:761px) and (max-width:1000px){
  .route-skeleton-service-card:nth-child(1),.route-skeleton-service-card:nth-child(2),.route-skeleton-service-card:nth-child(7),.route-skeleton-service-card:nth-child(8){min-height:461px}
}
@media(max-width:900px){
  .route-skeleton-page{width:min(calc(100% - 48px),720px)}
  .route-skeleton-home-services,.route-skeleton-home-final,.route-skeleton-booster-list,.route-skeleton-footer{width:min(calc(100% - 48px),720px)}
  .route-skeleton-privacy-hero-inner{width:min(calc(100% - 48px),720px);padding:72px 0 75px}
  .route-skeleton-privacy-layout{grid-template-columns:170px minmax(0,1fr);gap:38px;width:min(calc(100% - 48px),720px)}
  .route-skeleton-privacy-aside-title-tablet-line{display:block}
  .route-skeleton-privacy-heading{height:29px}
  .route-skeleton-privacy-heading :deep(.ui-skeleton){height:14px}
  .route-skeleton-privacy-notice{margin-bottom:46px}
  .route-skeleton-privacy-notice-copy{grid-template-rows:repeat(4,8px);min-height:73px}
  .route-skeleton-privacy-notice-line:nth-child(n+3){display:block}
  .route-skeleton-privacy-bullets{min-height:149px}
  .route-skeleton-privacy-lines-desktop,.route-skeleton-privacy-lines-mobile,
  .route-skeleton-privacy-bullet-lines-desktop,.route-skeleton-privacy-bullet-lines-mobile{display:none}
  .route-skeleton-privacy-lines-tablet,.route-skeleton-privacy-bullet-lines-tablet{display:grid}
  .route-skeleton-privacy-cta{width:min(calc(100% - 48px),720px)}
  .route-skeleton-privacy-lines{gap:16.36px;padding-bottom:16.36px}
  .route-skeleton-privacy-bullet-lines{gap:8.27px}
  .route-skeleton-boosters-hero-inner{width:calc(100% - 64px)}
  .route-skeleton-roster-index{right:0;width:150px}
  .route-skeleton-filters{grid-template-columns:repeat(3,minmax(0,1fr))}
  .route-skeleton-search{grid-column:1/-1}
  .route-skeleton-home-section-heading{gap:26px}
  .route-skeleton-carousel-cards{grid-template-columns:repeat(2,minmax(0,1fr))}
  .route-skeleton-carousel-card:last-child{display:none}
  .route-skeleton-home-journey-inner{width:min(calc(100% - 48px),720px);gap:44px}
  .route-skeleton-home-trust-inner{width:min(calc(100% - 48px),720px);grid-template-columns:1fr 1fr;gap:26px}
  .route-skeleton-trust-list{grid-column:2}
}
@media(min-width:681px) and (max-width:900px){
  .route-skeleton-privacy-section:nth-child(1),
  .route-skeleton-privacy-section:nth-child(2),
  .route-skeleton-privacy-section:nth-child(3),
  .route-skeleton-privacy-section:nth-child(5),
  .route-skeleton-privacy-section:nth-child(6){padding:30.5px 0}
  .route-skeleton-privacy-section:nth-child(4){padding:30px 0}
}
@media(max-width:760px){
  .route-skeleton-services .route-skeleton-service-catalog,.route-skeleton-services .route-skeleton-catalog-cta,.route-skeleton-services .route-skeleton-footer{width:calc(100% - 36px)}
  .route-skeleton-services-hero{min-height:auto;align-items:flex-start}
  .route-skeleton-services-hero-inner{width:calc(100% - 36px);padding:68px 0 121px}
  .route-skeleton-services-hero-content{width:100%}
  .route-skeleton-services-eyebrow{gap:10px}
  .route-skeleton-services-title{gap:4px;margin:22px 0 16px}
  .route-skeleton-services-title :deep(.ui-skeleton){height:clamp(48px,14vw,70px)}
  .route-skeleton-services-title :deep(.ui-skeleton:first-child){width:92%}
  .route-skeleton-services-title :deep(.ui-skeleton:nth-child(2)){width:94%}
  .route-skeleton-services-title-mobile-line{display:block;width:66%}
  .route-skeleton-services-copy{width:min(420px,100%);gap:15px}
  .route-skeleton-services-copy :deep(.ui-skeleton:last-child){width:72%}
  .route-skeleton-catalog-index{top:auto;right:0;bottom:55px;width:143px;padding:8px 0 8px 12px}
  .route-skeleton-catalog-index :deep(.ui-skeleton){width:120px;height:12px}
  .route-skeleton-catalog-index :deep(.ui-skeleton:first-child){width:90px}
  .route-skeleton-catalog-index :deep(.ui-skeleton:last-child){width:70px;margin-top:3px}
  .route-skeleton-services-caption{right:0;bottom:17px}
  .route-skeleton-services-caption :deep(.ui-skeleton){width:196px;height:7px}
  .route-skeleton-service-catalog{padding:64px 0 25px}
  .route-skeleton-catalog-heading{grid-template-columns:1fr;gap:15px;margin-bottom:27px}
  .route-skeleton-catalog-title>div{margin-top:14px}
  .route-skeleton-catalog-title>div :deep(.ui-skeleton){height:42px}
  .route-skeleton-catalog-title>div :deep(.ui-skeleton:last-child){width:145px}
  .route-skeleton-catalog-intro{justify-self:start;gap:12px}
  .route-skeleton-catalog-intro :deep(.ui-skeleton:last-child){width:76%}
  .route-skeleton-service-grid{grid-template-columns:1fr;gap:14px}
  .route-skeleton-service-card{min-height:367px;padding:13px}
  .route-skeleton-service-card:nth-child(-n+3){min-height:367px}
  .route-skeleton-service-card:nth-child(1),.route-skeleton-service-card:nth-child(7){min-height:385px}
  .route-skeleton-service-card:nth-child(5){min-height:348px}
  .route-skeleton-service-image{aspect-ratio:16/8}
  .route-skeleton-service-card-content{padding:14px 2px 7px}
  .route-skeleton-card-title{height:23px}
  .route-skeleton-card-summary :deep(.ui-skeleton:last-child){width:76%}
  .route-skeleton-service-details{display:flex;flex-wrap:wrap;gap:5px 14px;padding:9px 2px 13px}
  .route-skeleton-service-details :deep(.ui-skeleton){width:90px;height:8px}
  .route-skeleton-service-details :deep(.ui-skeleton:nth-child(2)){width:68px}
  .route-skeleton-service-details :deep(.ui-skeleton:last-child){width:140px}
  .route-skeleton-card-footer{margin:2px 0 3px}
  .route-skeleton-catalog-cta{grid-template-columns:1fr;gap:18px;margin-top:35px;padding:55px 0 70px}
  .route-skeleton-cta-eyebrow{grid-column:auto}
  .route-skeleton-cta-title{gap:0;margin:0}
  .route-skeleton-cta-title :deep(.ui-skeleton){height:43px}
  .route-skeleton-cta-title :deep(.ui-skeleton:first-child){width:74%}
  .route-skeleton-cta-title :deep(.ui-skeleton:nth-child(2)){width:52%}
  .route-skeleton-cta-title-mobile-line{display:block;width:86%}
  .route-skeleton-cta-title-mobile-line-secondary{display:block;width:56%}
  .route-skeleton-cta-button{grid-column:auto;grid-row:auto;margin:0}
  .route-skeleton-services .route-skeleton-footer{padding:20px 0 24px}
}
@media(max-width:680px){
  .route-skeleton-home-services,.route-skeleton-home-final,.route-skeleton-booster-list,.route-skeleton-footer{width:calc(100% - 36px)}
  .route-skeleton-privacy-hero-inner{width:calc(100% - 36px);padding:68px 0 72px}
  .route-skeleton-privacy-title{margin:24px 0 18px}
  .route-skeleton-privacy-title :deep(.ui-skeleton){width:92%;height:clamp(47.3px,12.18vw,69.6px)}
  .route-skeleton-privacy-title :deep(.ui-skeleton:nth-child(2)){width:78%}
  .route-skeleton-privacy-title-mobile-line{display:block;width:75%}
  .route-skeleton-privacy-title-mobile-line:last-child{width:64%}
  .route-skeleton-privacy-hero-copy{gap:13px;padding-bottom:0}
  .route-skeleton-privacy-hero-copy :deep(.ui-skeleton:nth-child(2)){width:96%}
  .route-skeleton-privacy-hero-copy-mobile-line{display:block}
  .route-skeleton-privacy-hero-copy-mobile-line:last-child{width:74%}
  .route-skeleton-privacy-layout{display:block;width:calc(100% - 36px);padding:55px 0}
  .route-skeleton-privacy-section:nth-child(n){padding:25px 0}
  .route-skeleton-privacy-aside{min-height:146px;margin-bottom:38px;padding-bottom:23px}
  .route-skeleton-privacy-aside-title-tablet-line{display:none}
  .route-skeleton-privacy-notice{margin-bottom:28px;padding:14px}
  .route-skeleton-privacy-notice-copy{grid-template-rows:repeat(4,8px);min-height:85px}
  .route-skeleton-privacy-section{grid-template-columns:30px minmax(0,1fr);gap:10px;padding:25px 0}
  .route-skeleton-privacy-heading{height:32px}
  .route-skeleton-privacy-heading :deep(.ui-skeleton){height:14px}
  .route-skeleton-privacy-section:nth-child(2) .route-skeleton-privacy-heading,
  .route-skeleton-privacy-section:nth-child(3) .route-skeleton-privacy-heading,
  .route-skeleton-privacy-section:nth-child(4) .route-skeleton-privacy-heading,
  .route-skeleton-privacy-section:nth-child(5) .route-skeleton-privacy-heading{height:64px}
  .route-skeleton-privacy-section:nth-child(2) .route-skeleton-privacy-heading :deep(.ui-skeleton),
  .route-skeleton-privacy-section:nth-child(3) .route-skeleton-privacy-heading :deep(.ui-skeleton),
  .route-skeleton-privacy-section:nth-child(4) .route-skeleton-privacy-heading :deep(.ui-skeleton),
  .route-skeleton-privacy-section:nth-child(5) .route-skeleton-privacy-heading :deep(.ui-skeleton){height:18px}
  .route-skeleton-privacy-lines-desktop,.route-skeleton-privacy-lines-tablet,
  .route-skeleton-privacy-bullet-lines-desktop,.route-skeleton-privacy-bullet-lines-tablet{display:none}
  .route-skeleton-privacy-lines-mobile,.route-skeleton-privacy-bullet-lines-mobile{display:grid}
  .route-skeleton-privacy-lines{gap:13.28px;padding-bottom:13.28px}
  .route-skeleton-privacy-bullets{min-height:209px}
  .route-skeleton-privacy-bullet-lines{gap:6.28px}
  .route-skeleton-privacy-cta{align-items:flex-start;flex-direction:column;gap:22px;width:calc(100% - 36px);padding:55px 0 70px}
  .route-skeleton-privacy-cta-title :deep(.ui-skeleton){height:43.2px}
  .route-skeleton-privacy-cta-button{margin:0}
  .route-skeleton-home-hero{min-height:auto;align-items:flex-start}
  .route-skeleton-home-hero-inner{width:calc(100% - 36px);min-height:auto;display:flex;align-items:stretch;flex-direction:column}
  .route-skeleton-home-hero-content{width:100%;margin:0;padding:83px 0 145px}
  .route-skeleton-home-title{gap:5px;margin:27px 0 20px}
  .route-skeleton-home-title :deep(.ui-skeleton){height:clamp(48px,13.5vw,74px)}
  .route-skeleton-home-title :deep(.ui-skeleton:first-child){width:94%}
  .route-skeleton-home-title :deep(.ui-skeleton:last-child){width:80%}
  .route-skeleton-home-copy{gap:11px}
  .route-skeleton-home-actions{align-items:flex-start;flex-direction:column;gap:16px;margin-top:30px}
  .route-skeleton-home-aside{position:relative;top:auto;right:auto;align-self:flex-end;width:auto;margin:-119px 0 82px;padding:10px 0 10px 15px}
  .route-skeleton-home-aside-rule{margin:10px 0}
  .route-skeleton-home-caption{right:0;bottom:20px}
  .route-skeleton-home-caption :deep(.ui-skeleton){width:145px}
  .route-skeleton-boosters-hero{min-height:auto;align-items:flex-start}
  .route-skeleton-boosters-hero-inner{width:calc(100% - 36px);min-height:0;display:block}
  .route-skeleton-boosters-hero-content{width:100%;padding:75px 0 120px}
  .route-skeleton-boosters-title :deep(.ui-skeleton){height:clamp(55px,16vw,76px)}
  .route-skeleton-boosters-copy{width:min(360px,100%)}
  .route-skeleton-roster-index{top:auto;right:0;bottom:58px;width:128px;padding-left:12px}
  .route-skeleton-roster-number{width:34px;height:30px}
  .route-skeleton-roster-label{width:68px;height:7px}
  .route-skeleton-roster-caption{width:112px;height:7px}
  .route-skeleton-boosters-caption{right:0;bottom:20px}
  .route-skeleton-boosters-caption :deep(.ui-skeleton){width:125px}
  .route-skeleton-hero{min-height:330px;padding:55px 0}
  .route-skeleton-title{height:38px}
  .route-skeleton-team-heading{align-items:flex-start;flex-direction:column;gap:16px}
  .route-skeleton-booster-list{padding:62px 0 73px}
  .route-skeleton-team-title>div{margin-top:14px}
  .route-skeleton-team-title>div :deep(.ui-skeleton){width:100%;height:42px}
  .route-skeleton-team-title>div :deep(.ui-skeleton:last-child){width:70%}
  .route-skeleton-roster-count{margin:0}
  .route-skeleton-filters{grid-template-columns:1fr 1fr;gap:8px;padding:12px}
  .route-skeleton-filter{padding:5px 8px}
  .route-skeleton-booster-card{grid-template-columns:1fr}
  .route-skeleton-booster-image-wrap{min-height:0;aspect-ratio:4/3}
  .route-skeleton-booster-info{padding:27px 20px 25px}
  .route-skeleton-booster-details{min-height:390px}
  .route-skeleton-strengths{grid-template-columns:1fr;gap:8px}
  .route-skeleton-profile-footer{align-items:flex-start;flex-direction:column;gap:14px}
  .route-skeleton-pagination{flex-wrap:wrap;gap:6px}
  .route-skeleton-pagination-step{width:76px}
  .route-skeleton-pagination-status{width:76px}
  .route-skeleton-privacy .route-skeleton-footer{width:calc(100% - 36px);padding:20px 0 24px}
  .route-skeleton-home-services{padding:72px 0 75px}
  .route-skeleton-home-section-heading{grid-template-columns:1fr;gap:15px;margin-bottom:26px}
  .route-skeleton-home-section-title>div{margin-top:18px}
  .route-skeleton-home-section-title>div :deep(.ui-skeleton){height:48px}
  .route-skeleton-home-section-title>div :deep(.ui-skeleton:last-child){width:65%}
  .route-skeleton-home-section-copy{gap:10px}
  .route-skeleton-home-service{gap:12px;padding:19px 2px}
  .route-skeleton-home-service-title{width:190px;height:22px}
  .route-skeleton-home-service-description{width:100%}
  .route-skeleton-home-service-description-short{width:80%}
  .route-skeleton-home-service-action{width:62px;height:32px}
  .route-skeleton-home-carousel{margin-top:30px}
  .route-skeleton-carousel-title{height:30px}
  .route-skeleton-carousel-cards{grid-template-columns:1fr}
  .route-skeleton-carousel-card:not(:first-child){display:none}
  .route-skeleton-carousel-card{min-height:350px}
  .route-skeleton-home-journey-inner{width:calc(100% - 36px);grid-template-columns:1fr;gap:34px;padding:68px 0 70px}
  .route-skeleton-journey-copy{gap:12px}
  .route-skeleton-journey-title :deep(.ui-skeleton){height:48px}
  .route-skeleton-journey-action{margin-top:13px}
  .route-skeleton-journey-step{grid-template-columns:34px 1fr 18px;gap:10px;padding:16px 2px}
  .route-skeleton-step-title{width:180px;height:16px}
  .route-skeleton-step-copy{width:230px}
  .route-skeleton-home-trust{padding:55px 0}
  .route-skeleton-home-trust-inner{width:calc(100% - 36px);grid-template-columns:1fr;gap:16px}
  .route-skeleton-trust-title{gap:14px}
  .route-skeleton-trust-title>div :deep(.ui-skeleton){height:44px}
  .route-skeleton-trust-copy{gap:10px}
  .route-skeleton-trust-list{grid-column:auto;gap:10px;margin-top:7px}
  .route-skeleton-home-final{padding:68px 0 77px}
  .route-skeleton-final-title :deep(.ui-skeleton){height:42px}
  .route-skeleton-footer{display:grid;grid-template-columns:1fr 1fr;gap:12px;padding:16px 0}
  .route-skeleton-footer-copy{width:120px}
  .route-skeleton-footer-copy:nth-child(2){justify-self:end}
  .route-skeleton-footer-copy-short{justify-self:end}
}
@media(prefers-reduced-motion:reduce){
  .route-skeleton-screen :deep(.ui-skeleton){animation:none}
  .route-skeleton-enter-active,.route-skeleton-leave-active{transition:none}
}
</style>
