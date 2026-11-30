<script setup lang="ts">
import useEmblaCarousel from 'embla-carousel-vue'
import { ArrowRight, ChevronLeft, ChevronRight } from 'lucide-vue-next'
import type { ServiceCatalogItem } from '~/data/serviceCatalog'

defineProps<{
  services: ServiceCatalogItem[]
}>()

const [viewportRef, emblaApi] = useEmblaCarousel({
  align: 'start',
  containScroll: 'trimSnaps',
})
const canScrollPrevious = ref(false)
const canScrollNext = ref(false)

function updateControls() {
  canScrollPrevious.value = emblaApi.value?.canScrollPrev() ?? false
  canScrollNext.value = emblaApi.value?.canScrollNext() ?? false
}

function scrollPrevious() {
  emblaApi.value?.scrollPrev()
}

function scrollNext() {
  emblaApi.value?.scrollNext()
}

watch(emblaApi, (api, previousApi) => {
  previousApi?.off('select', updateControls)
  previousApi?.off('reInit', updateControls)
  api?.on('select', updateControls)
  api?.on('reInit', updateControls)
  updateControls()
})

onBeforeUnmount(() => {
  emblaApi.value?.off('select', updateControls)
  emblaApi.value?.off('reInit', updateControls)
})
</script>

<template>
  <section class="service-carousel" role="region" aria-roledescription="carrusel" aria-label="Catálogo de servicios">
    <div class="service-carousel-heading">
      <div>
        <div class="eyebrow">CATÁLOGO DE SERVICIOS</div>
        <h3>Encuentra tu próxima aventura.</h3>
      </div>
    </div>
    <div ref="viewportRef" class="service-carousel-viewport">
      <div class="service-carousel-track">
        <div v-for="service in services" :key="service.slug" class="service-carousel-slide">
          <NuxtLink :to="`/servicios#${service.slug}`" class="service-carousel-card">
            <div class="service-carousel-image">
              <img :src="`/images/services/${service.image}`" :alt="service.alt" loading="lazy" />
            </div>
            <div class="service-carousel-copy">
              <h4>{{ service.title }}</h4>
              <p>{{ service.summary }}</p>
            </div>
            <ul class="service-carousel-tags">
              <li v-for="item in service.items.slice(0, 2)" :key="item">{{ item }}</li>
            </ul>
            <span class="service-carousel-link">Ver servicio <ArrowRight :size="15" /></span>
          </NuxtLink>
        </div>
      </div>
    </div>
    <div class="service-carousel-controls" role="group" aria-label="Controles del carrusel">
      <Button type="button" variant="outline" size="icon" aria-label="Servicios anteriores" :disabled="!canScrollPrevious" @click="scrollPrevious">
        <ChevronLeft :size="18" />
      </Button>
      <Button type="button" variant="outline" size="icon" aria-label="Siguientes servicios" :disabled="!canScrollNext" @click="scrollNext">
        <ChevronRight :size="18" />
      </Button>
    </div>
  </section>
</template>

<style scoped>
.service-carousel{margin-top:42px}
.service-carousel-heading{display:flex;align-items:end;justify-content:space-between;gap:20px;margin-bottom:20px}
.service-carousel-heading h3{margin:10px 0 0;color:#e8e0ce;font:500 clamp(1.7rem,3vw,2.4rem)/1 'Cormorant Garamond',serif}
.service-carousel-controls{display:flex;align-items:center;justify-content:center;gap:13px;margin:24px auto 0}
.service-carousel-controls :deep(button){width:42px;height:42px;border:1px solid #b48c4f66!important;border-radius:50%!important;background:#171e18!important;color:#d2ac70!important;transition:background .2s,color .2s,border-color .2s}
.service-carousel-controls :deep(button:hover:not(:disabled)){border-color:#c9a366!important;background:#c9a366!important;color:#151a15!important}
.service-carousel-controls :deep(button:disabled){opacity:.38}
.service-carousel-controls>span{color:#aaa99e;font-size:.62rem;letter-spacing:.11em;text-transform:uppercase}
.service-carousel-viewport{overflow:hidden}
.service-carousel-track{display:flex;margin-left:-14px;touch-action:pan-y pinch-zoom}
.service-carousel-slide{box-sizing:border-box;flex:0 0 33.333%;min-width:0;padding-left:14px}
.service-carousel-card{height:100%;min-height:100%;display:flex;flex-direction:column;padding:11px;border:1px solid #b48c4f55;border-radius:4px;background:linear-gradient(155deg,#1b231d,#151b17);color:inherit;text-decoration:none;transition:transform .2s,border-color .2s,background .2s,box-shadow .2s}
.service-carousel-card:hover{transform:translateY(-4px);border-color:#c9a366;background:#1c241d;box-shadow:0 12px 30px #0005}
.service-carousel-card:focus-visible{outline:2px solid #d0a568;outline-offset:3px}
.service-carousel-image{position:relative;overflow:hidden;aspect-ratio:16/9;border-radius:2px;background:#1d251e}
.service-carousel-image img{display:block;width:100%;height:100%;object-fit:cover;filter:saturate(.76);transition:transform .4s,filter .3s}
.service-carousel-card:hover .service-carousel-image img{transform:scale(1.04);filter:saturate(1)}
.service-carousel-copy{padding:14px 2px 6px}
.service-carousel-copy h4{margin:0 0 7px;color:#e8e0ce;font:500 1.45rem/1.05 'Cormorant Garamond',serif}
.service-carousel-copy p{display:-webkit-box;overflow:hidden;margin:0;color:#aaa99e;font-size:.7rem;line-height:1.6;-webkit-box-orient:vertical;-webkit-line-clamp:3}
.service-carousel-tags{display:flex;flex-wrap:wrap;gap:6px;margin:auto 0 13px;padding:12px 2px 0;list-style:none}
.service-carousel-tags li{padding:4px 8px;border:1px solid #b48c4f40;border-radius:999px;background:#b48c4f0a;color:#c0b9a8;font-size:.57rem;line-height:1.25}
.service-carousel-link{display:flex;align-items:center;gap:7px;padding:9px 2px 2px;border-top:1px solid #b48c4f33;color:#d2ac70;font-size:.67rem}
@media(max-width:900px){.service-carousel-slide{flex-basis:50%}}
@media(max-width:600px){.service-carousel{margin-top:30px}.service-carousel-heading h3{font-size:1.7rem}.service-carousel-slide{flex-basis:84%}.service-carousel-card{min-height:350px}.service-carousel-copy h4{font-size:1.6rem}.service-carousel-controls{margin-top:20px}.service-carousel-controls>span{font-size:.55rem}}
@media(prefers-reduced-motion:reduce){.service-carousel-card,.service-carousel-image img{transition:none}}
</style>
