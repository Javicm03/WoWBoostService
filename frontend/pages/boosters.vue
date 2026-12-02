<script setup lang="ts">
import { motion } from 'motion-v'
import { CheckboxIndicator, CheckboxRoot } from 'reka-ui'
import { ArrowRight, Check, ChevronLeft, ChevronRight, Search, Sparkles, Swords, X } from 'lucide-vue-next'
import { toast } from 'vue-sonner'
import UiSkeleton from '~/components/ui/UiSkeleton.vue'

const { openAgent } = useAgentChat()
const config = useRuntimeConfig()
const requestModalOpen = ref(false)
const requestSending = ref(false)
const requestError = ref('')
const requestSuccess = ref('')
const selectedBooster = ref('Insanity')
const boosterNameQuery = ref('')
const selectedRace = ref('')
const selectedFaction = ref('')
const selectedClass = ref('')
const currentPage = ref(1)
const boostersPerPage = 4
const loadedBoosterImages = ref(new Set<string>())
const skeletonMinimumElapsed = ref(false)
const dataSharingConsent = ref(false)
let skeletonRevealTimer: ReturnType<typeof setTimeout> | undefined
const request = ref({ name: '', email: '', service: '', details: '' })
const availableServices = [
  'Mejora en JcJ', 'Ayuda en bandas', 'Ayuda en mazmorras', 'Subida de nivel',
  'Servicios de oro', 'Mejora de profesiones', 'Mejora de equipo',
  'Mejora de reputación', 'Obtención de monturas',
]

function openRequestModal(boosterName = 'Insanity') {
  selectedBooster.value = boosterName
  requestModalOpen.value = true
  requestError.value = ''
  requestSuccess.value = ''
  dataSharingConsent.value = false
}

function markBoosterImageLoaded(name: string) {
  if (loadedBoosterImages.value.has(name)) return
  loadedBoosterImages.value = new Set(loadedBoosterImages.value).add(name)
}

function isBoosterLoaded(name: string) {
  return skeletonMinimumElapsed.value && loadedBoosterImages.value.has(name)
}

onMounted(() => {
  skeletonRevealTimer = setTimeout(() => {
    skeletonMinimumElapsed.value = true
  }, 700)
  nextTick(() => {
    document.querySelectorAll<HTMLImageElement>('.booster-image[data-booster-name]').forEach((image) => {
      const name = image.dataset.boosterName
      if (image.complete && name) markBoosterImageLoaded(name)
    })
  })
})

onBeforeUnmount(() => {
  if (skeletonRevealTimer) clearTimeout(skeletonRevealTimer)
})

useHead({
  title: 'Boosters | Azeroth Boosters',
  meta: [{ name: 'description', content: 'Conoce al equipo de boosters de Azeroth Boosters.' }],
})

const boosters = [
  {
    name: 'Insanity',
    cardClass: 'insanity-card',
    image: '/team/insanity.png',
    alt: 'Insanity, pícaro gnomo de la Alianza con dos dagas',
    faction: 'ALIANZA',
    classLabel: 'PÍCARO',
    identity: 'Gnomo',
    availability: 'Disponible para nuevas aventuras',
    description: 'Especialista en servicios de boost, con minería e ingeniería al máximo nivel y todas las profesiones secundarias desarrolladas para echar una mano cuando haga falta. Conoce WoW Classic y Retail, las mazmorras y las bandas, y adapta cada encargo al objetivo de quien juega.',
    strengths: ['Minería e ingeniería al máximo nivel', 'Profesiones secundarias desarrolladas', 'Conocimiento de WoW Classic y Retail'],
  },
  {
    name: 'Uthred',
    cardClass: 'uthred-card',
    image: '/team/uthred.jpeg',
    alt: 'Uthred, guerrero humano equipado para combatir en WoW Hardcore',
    faction: 'ALIANZA',
    classLabel: 'GUERRERO',
    identity: 'Humano',
    availability: 'Disponible para nuevas aventuras',
    description: 'Jugador experimentado de WoW Hardcore, especializado en superar cada desafío con preparación, disciplina y conocimiento del riesgo. Domina la clase guerrero tanto como tanque como DPS, y combina herrería y minería para fabricar, mejorar y mantener el equipo listo para la próxima aventura.',
    strengths: ['Experto en WoW Hardcore', 'Guerrero tanque y DPS', 'Herrería y minería'],
  },
  {
    name: 'Knario',
    cardClass: 'knario-card',
    image: '/team/knario.png',
    alt: 'Knario, elfo de la noche cazador junto a su mascota',
    faction: 'ALIANZA',
    classLabel: 'CAZADOR',
    identity: 'Elfo de la noche',
    availability: 'Disponible para nuevas aventuras',
    description: 'Su cuenta principal está actualmente baneada; mientras tanto, se dedica al farmeo y la venta de oro con su cazador. Tiene un amplio conocimiento de la clase y destaca por su dedicación a optimizar el rendimiento y analizar parses en las raids.',
    strengths: ['Farmeo y venta de oro con cazador', 'Amplio conocimiento de la clase', 'Dedicación a analizar parses en raids'],
  },
  {
    name: 'Padre Grombel',
    cardClass: 'padre-grombel-card',
    image: '/team/grombel.jpeg',
    alt: 'Padre Grombel, sacerdote humano de la Alianza',
    faction: 'ALIANZA',
    classLabel: 'SACERDOTE',
    identity: 'Humano',
    availability: 'Disponible para nuevas aventuras',
    description: 'Roleplayer experto, lleva la palabra del Señor por Azeroth. Ofrece servicios a un precio más económico; los resultados pueden variar y no se garantiza que cada encargo salga a la perfección. No puede hacer dps, solo puede curar llevando la rama sagrado a su máximo potencial.',
    strengths: ['Roleplay y narración en Azeroth', 'Sacerdote en la rama Sagrado', 'Servicios a precio más económico'],
  },
  {
    name: 'January',
    cardClass: 'january-card',
    image: '/team/january.jpeg',
    alt: 'January, paladín no-muerto de la Horda',
    faction: 'HORDA',
    classLabel: 'PALADÍN',
    identity: 'No-Muerto',
    availability: 'Disponible para nuevas aventuras',
    description: 'Experto en tanquear todo tipo de mazmorras y con buen conocimiento de WoW Hardcore. No le interesa perseguir parses en raids: prefiere ayudar a sus amigos y disfrutar del juego en grupo. Ofrece precios económicos para que más gente pueda aventurarse por Azeroth.',
    strengths: ['Experto tanqueando todo tipo de mazmorras', 'Buen conocimiento de WoW Hardcore', 'Le encanta ayudar a sus amigos'],
  },
  {
    name: 'Taleguero',
    cardClass: 'knario-card taleguero-card',
    image: '/team/taleguero.jpeg',
    alt: 'Taleguero, cazador orco de la Horda',
    faction: 'HORDA',
    classLabel: 'CAZADOR',
    identity: 'Orco',
    availability: 'Disponible para nuevas aventuras',
    description: 'Main hunter desde 2005, ha acompañado a su cazador durante años y conoce la clase a la perfección. Domina sus rotaciones, sabe adaptarse a cada enfrentamiento y entiende cómo sacar el máximo partido al hunter para lograr parses destacados. Su experiencia le permite ajustar prioridades y decisiones a lo que pide cada combate.',
    strengths: ['Main hunter desde 2005', 'Rotaciones y enfrentamientos de cazador', 'Optimización del rendimiento y los parses'],
  },
]

const raceOptions = [...new Set(boosters.map(booster => booster.identity))]
  .sort((a, b) => a.localeCompare(b, 'es'))
const factionOptions = [...new Set(boosters.map(booster => booster.faction))]
const classOptions = [...new Set(boosters.map(booster => booster.classLabel))]
  .sort((a, b) => a.localeCompare(b, 'es'))

const filteredBoosters = computed(() => {
  const query = boosterNameQuery.value.trim().toLocaleLowerCase('es')
  return boosters.filter((booster) => {
    const matchesName = !query || booster.name.toLocaleLowerCase('es').includes(query)
    const matchesRace = !selectedRace.value || booster.identity === selectedRace.value
    const matchesFaction = !selectedFaction.value || booster.faction === selectedFaction.value
    const matchesClass = !selectedClass.value || booster.classLabel === selectedClass.value
    return matchesName && matchesRace && matchesFaction && matchesClass
  })
})

const pageCount = computed(() => Math.ceil(filteredBoosters.value.length / boostersPerPage))
const paginatedBoosters = computed(() => {
  const start = (currentPage.value - 1) * boostersPerPage
  return filteredBoosters.value.slice(start, start + boostersPerPage)
})

watch([boosterNameQuery, selectedRace, selectedFaction, selectedClass], () => {
  currentPage.value = 1
})

const hasActiveFilters = computed(() =>
  !!boosterNameQuery.value.trim() || !!selectedRace.value || !!selectedFaction.value || !!selectedClass.value,
)

function clearBoosterFilters() {
  boosterNameQuery.value = ''
  selectedRace.value = ''
  selectedFaction.value = ''
  selectedClass.value = ''
}

function goToPage(page: number) {
  if (page < 1 || page > pageCount.value) return
  currentPage.value = page
}

function showRequestError(message: string) {
  requestError.value = message
  toast.error('No se pudo enviar la solicitud', { description: message })
}

async function submitBoostRequest() {
  if (requestSending.value) return
  requestSending.value = true
  requestError.value = ''
  requestSuccess.value = ''
  if (dataSharingConsent.value !== true) {
    showRequestError('Debes aceptar que tus datos se compartan con el booster para enviar la solicitud.')
    requestSending.value = false
    return
  }
  const cleanName = request.value.name.trim()
  const cleanEmail = request.value.email.trim()
  if (cleanName.length < 2) {
    showRequestError(`Escribe tu nombre para que ${selectedBooster.value} sepa a quién responder.`)
    requestSending.value = false
    return
  }
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(cleanEmail)) {
    showRequestError('Escribe un correo válido, por ejemplo nombre@gmail.com.')
    requestSending.value = false
    return
  }
  if (!request.value.service) {
    showRequestError('Selecciona el servicio que te interesa.')
    requestSending.value = false
    return
  }
  try {
    const result = await $fetch<{ message: string }>(`${config.public.apiBase}/api/boosters/contact`, {
      method: 'POST',
      body: { ...request.value, name: cleanName, email: cleanEmail, booster: selectedBooster.value, data_sharing_consent: true },
    })
    requestSuccess.value = result.message
    if (result.message.includes('No hemos podido enviar el correo de confirmación')) {
      toast.warning('Solicitud enviada, pero sin correo de confirmación', { description: result.message })
    } else {
      toast.success('Solicitud enviada al equipo', { description: result.message })
    }
    request.value = { name: '', email: '', service: '', details: '' }
    dataSharingConsent.value = false
  } catch (error: any) {
    const detail = error?.data?.detail
    if (typeof detail === 'string') showRequestError(detail)
    else if (error?.statusCode === 422) showRequestError('Revisa tu nombre, correo y el servicio seleccionado.')
    else if (error?.statusCode === 400) showRequestError('Revisa los datos del formulario e inténtalo de nuevo.')
    else showRequestError('No se pudo conectar con la API o el navegador bloqueó la petición. Comprueba el backend e inténtalo de nuevo.')
  } finally {
    requestSending.value = false
  }
}
</script>

<template>
  <div class="site-shell boosters-page">
    <main>
      <motion.section class="hero boosters-hero" :initial="{ opacity: 0, y: 16 }" :animate="{ opacity: 1, y: 0 }" :transition="{ duration: 0.5, ease: [0.22, 1, 0.36, 1] }">
        <div class="boosters-hero-inner">
          <div class="eyebrow"><span class="eyebrow-line" /> REGISTRO DE GREMIO <span class="eyebrow-divider"></span></div>
          <h1>Conoce a quien<br /><em>va contigo.</em></h1>
          <p>Una pequeña comunidad de jugadores que conoce Azeroth por dentro. Conoce a quienes pueden acompañarte en tu próxima aventura.</p>
          <NuxtLink to="/servicios" class="hero-link">Explorar el catálogo <ArrowRight :size="16" /></NuxtLink>
        </div>
        <aside class="roster-index"><span>{{ String(boosters.length).padStart(2, '0') }}</span><i /> <p>BOOSTERS<br />ALIANZA · HORDA · AZEROTH</p></aside>
        <div class="hero-caption"><span class="caption-line" /> PERSONAS, NO ALGORITMOS</div>
      </motion.section>

      <motion.section class="team-section container" :initial="{ opacity: 0, y: 22 }" :whileInView="{ opacity: 1, y: 0 }" :inViewOptions="{ once: true, amount: 0.1 }" :transition="{ duration: 0.55, ease: [0.22, 1, 0.36, 1] }">
        <div class="team-heading">
          <div>
            <div class="eyebrow">FICHA DEL GREMIO</div>
            <h2>La persona detrás del<br /><em>personaje.</em></h2>
          </div>
          <span class="roster-count" aria-live="polite"><span class="online-dot" /> {{ filteredBoosters.length }} de {{ boosters.length }} boosters</span>
        </div>

        <div class="booster-filters" role="search" aria-label="Buscar y filtrar boosters">
          <label class="booster-search">
            <Search :size="17" aria-hidden="true" />
            <span class="sr-only">Buscar booster por nombre</span>
            <input v-model="boosterNameQuery" type="search" placeholder="Buscar por nombre" autocomplete="off" />
          </label>
          <label class="booster-filter">
            <span>Raza</span>
            <select v-model="selectedRace">
              <option value="">Todas las razas</option>
              <option v-for="race in raceOptions" :key="race" :value="race">{{ race }}</option>
            </select>
          </label>
          <label class="booster-filter">
            <span>Facción</span>
            <select v-model="selectedFaction">
              <option value="">Todas las facciones</option>
              <option v-for="faction in factionOptions" :key="faction" :value="faction">{{ faction }}</option>
            </select>
          </label>
          <label class="booster-filter">
            <span>Clase</span>
            <select v-model="selectedClass">
              <option value="">Todas las clases</option>
              <option v-for="className in classOptions" :key="className" :value="className">{{ className }}</option>
            </select>
          </label>
          <button v-if="hasActiveFilters" class="booster-filters-clear" type="button" @click="clearBoosterFilters">
            <X :size="14" aria-hidden="true" /> Limpiar filtros
          </button>
        </div>

        <p v-if="filteredBoosters.length === 0" class="booster-filter-empty" role="status">
          No hay boosters que coincidan con la búsqueda y los filtros.
        </p>

        <motion.article v-for="(booster, index) in paginatedBoosters" :key="booster.name" class="booster-card roster-spotlight" :class="booster.cardClass" layout :initial="{ opacity: 0, y: 20 }" :animate="{ opacity: 1, y: 0 }" :transition="{ duration: 0.42, delay: index * 0.07, ease: [0.22, 1, 0.36, 1] }">
           <div class="booster-image-wrap">
             <img class="booster-image" :class="{ 'booster-image-loading': !isBoosterLoaded(booster.name) }" :src="booster.image" :alt="booster.alt" :data-booster-name="booster.name" loading="lazy" decoding="async" @load="markBoosterImageLoaded(booster.name)" @error="markBoosterImageLoaded(booster.name)" />
             <UiSkeleton v-if="!isBoosterLoaded(booster.name)" class="booster-image-skeleton" />
             <span class="faction-badge"><img class="faction-crest" :src="booster.faction === 'HORDA' ? '/images/horde-crest.png' : '/images/alliance-crest.png'" alt="" aria-hidden="true" /> {{ booster.faction }}</span>
           </div>
           <div class="booster-info" :aria-busy="!isBoosterLoaded(booster.name)">
             <div v-if="!isBoosterLoaded(booster.name)" class="booster-loading-skeleton" role="status" :aria-label="`Cargando ficha de ${booster.name}`">
               <UiSkeleton class="skeleton-kicker" />
               <UiSkeleton class="skeleton-title" />
               <UiSkeleton class="skeleton-meta" />
               <div class="skeleton-description">
                 <UiSkeleton />
                 <UiSkeleton />
                 <UiSkeleton />
               </div>
               <UiSkeleton class="skeleton-section-heading" />
               <div class="skeleton-strengths">
                 <UiSkeleton />
                 <UiSkeleton />
                 <UiSkeleton />
               </div>
               <div class="skeleton-footer">
                 <UiSkeleton class="skeleton-availability" />
                 <UiSkeleton class="skeleton-button" />
               </div>
             </div>
             <template v-else>
               <div class="profile-kicker"><span class="online-dot" />{{ booster.classLabel }}</div>
               <h3>{{ booster.name }}</h3>
               <p class="class-line"><Swords :size="16" /> {{ booster.identity }} <span /> <span class="faction-name">{{ booster.faction }}</span></p>
               <p class="booster-description">{{ booster.description }}</p>
               <div class="expertise-heading"><Sparkles :size="15" /> ESPECIALIDADES</div>
               <ul class="strength-list">
                 <li v-for="strength in booster.strengths" :key="strength"><Check :size="15" /> {{ strength }}</li>
               </ul>
               <div class="profile-footer">
                 <span class="availability"><span class="online-dot" /> {{ booster.availability }}</span>
                 <Button variant="primary" size="sm" class="profile-link" type="button" @click="openRequestModal(booster.name)">Solicitar un boost <ArrowRight :size="15" /></Button>
               </div>
             </template>
           </div>
         </motion.article>

        <nav v-if="pageCount > 1" class="booster-pagination" aria-label="Paginación de boosters">
            <button class="pagination-step" type="button" :disabled="currentPage === 1" @click="goToPage(currentPage - 1)">
              <ChevronLeft :size="16" aria-hidden="true" /> Anterior
            </button>
            <button
              v-for="page in pageCount"
              :key="page"
              class="pagination-page"
              type="button"
              :aria-label="`Ir a la página ${page}`"
              :aria-current="currentPage === page ? 'page' : undefined"
              @click="goToPage(page)"
            >
              {{ page }}
            </button>
            <span class="pagination-status" aria-live="polite">Página {{ currentPage }} de {{ pageCount }}</span>
            <button class="pagination-step" type="button" :disabled="currentPage === pageCount" @click="goToPage(currentPage + 1)">
              Siguiente <ChevronRight :size="16" aria-hidden="true" />
            </button>
        </nav>

        <p class="roster-note">El precio y la disponibilidad de cada servicio se confirman con el equipo antes de empezar.</p>
      </motion.section>
    </main>

    <footer class="container footer">
      <NuxtLink to="/" class="brand">
        <img class="brand-logo brand-logo-footer" src="/images/azeroth-boosters-logo.png" alt="" />
        <span>AZEROTH<span class="brand-sub">BOOSTERS</span></span>
      </NuxtLink>
      <span>Proyecto académico · Referencias de mercado de terceros</span>
      <NuxtLink to="/privacidad">Privacidad y confianza</NuxtLink>
      <span>© 2026 Azeroth Boosters</span>
    </footer>

    <div v-if="requestModalOpen" class="request-overlay">
      <section class="request-modal" role="dialog" aria-modal="true" aria-labelledby="request-title">
        <Button variant="ghost" size="icon" class="request-close" type="button" aria-label="Cerrar formulario" @click="requestModalOpen = false"><X :size="20" /></Button>
        <div class="eyebrow"><span class="eyebrow-line" /> CONTACTA CON {{ selectedBooster.toUpperCase() }}</div>
        <h2 id="request-title">Cuéntanos qué <em>necesitas.</em></h2>
        <p class="request-intro">Prepararemos un correo con los detalles del servicio para que {{ selectedBooster }} pueda responderte. No compartas contraseñas ni datos de acceso.</p>
        <form class="request-form" novalidate @submit.prevent="submitBoostRequest">
          <label>Tu nombre<input v-model="request.name" minlength="2" maxlength="100" autocomplete="name" placeholder="Nombre" /></label>
          <label>Tu correo electrónico<input v-model="request.email" type="email" maxlength="254" autocomplete="email" placeholder="nombre@ejemplo.com" /></label>
          <label>Servicio que te interesa<select v-model="request.service"><option disabled value="">Selecciona un servicio</option><option v-for="service in availableServices" :key="service" :value="service">{{ service }}</option></select></label>
          <label>Detalles para {{ selectedBooster }} <span class="optional-label">Opcional</span><textarea v-model="request.details" maxlength="1200" rows="4" placeholder="Cuéntanos tu objetivo, personaje, presupuesto aproximado o disponibilidad…" /></label>
          <div class="data-consent">
            <CheckboxRoot id="data-sharing-consent" v-model="dataSharingConsent" class="data-consent-checkbox" required aria-describedby="data-consent-help" :disabled="requestSending || !!requestSuccess" @update:model-value="requestError = ''">
              <CheckboxIndicator class="data-consent-indicator"><Check :size="14" /></CheckboxIndicator>
            </CheckboxRoot>
            <label class="data-consent-copy" for="data-sharing-consent">Acepto que mis datos y los detalles de mi solicitud se compartan con {{ selectedBooster }} para que pueda responderme.</label>
          </div>
          <p v-if="requestError" class="request-feedback error" role="alert">{{ requestError }}</p>
          <p v-if="requestSuccess" class="request-feedback success" role="status">{{ requestSuccess }}</p>
          <Button class="request-submit" type="submit" :disabled="requestSending || !!requestSuccess || dataSharingConsent !== true">{{ requestSending ? 'Enviando solicitud…' : requestSuccess ? 'Solicitud enviada' : `Enviar solicitud a ${selectedBooster}` }} <ArrowRight v-if="!requestSending" :size="16" /></Button>
          <small>Recibirás un correo de confirmación. El precio, la disponibilidad y cualquier reserva se confirman con el booster.</small>
        </form>
      </section>
    </div>
  </div>
</template>

<style scoped>
.nav-wrap{height:88px;display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #c29a5c33;position:relative;z-index:4}.brand{display:flex;align-items:center;gap:11px;color:#e8e1d2;font:700 .78rem 'DM Sans',sans-serif;letter-spacing:.17em;text-decoration:none}.brand-logo{display:block;width:68px;height:58px;object-fit:contain;flex:none;filter:drop-shadow(0 4px 10px #0008)}.brand-logo-footer{width:54px;height:46px}.brand-sub{display:block;font-size:.51rem;letter-spacing:.3em;color:#aa9c7b;margin-top:3px}.desktop-nav{display:flex;gap:34px;margin-left:60px}.desktop-nav a,.mobile-nav a{display:flex;align-items:center;gap:6px;color:#c6c0b1;text-decoration:none;font-size:.77rem;letter-spacing:.04em;transition:color .2s}.desktop-nav a:hover,.desktop-nav a.active,.mobile-nav a:hover{color:#d6ad6d}.nav-actions{display:flex;align-items:center;gap:18px}.region-pill{color:#b5ae9f;font-size:.7rem;display:flex;align-items:center;gap:7px}.online-dot{width:7px;height:7px;border-radius:50%;background:#83a27a;display:inline-block}.mobile-menu,.mobile-nav{display:none}
.boosters-hero{min-height:490px;display:flex;align-items:center;background:#111713}.boosters-hero::before{background-position:center 45%;filter:saturate(.65) sepia(.18)}.boosters-hero::after{background:linear-gradient(90deg,rgba(11,17,14,.9),rgba(14,19,15,.7) 58%,rgba(11,16,13,.3))}.boosters-hero-inner{position:relative;z-index:2;width:min(1240px,calc(100% - 64px));margin:0 auto;padding:88px 0 112px}.eyebrow-divider{color:#83765e}.boosters-hero h1{max-width:720px;margin:26px 0 17px;color:#eee6d6;font:500 clamp(4rem,8vw,6.9rem)/.86 'Cormorant Garamond',Georgia,serif;letter-spacing:-.035em}.boosters-hero h1 em,.team-heading h2 em{color:#d3ab6d;font-style:italic}.boosters-hero p{max-width:460px;color:#d0c9b9;font-size:.93rem;line-height:1.8}.hero-link{display:inline-flex;align-items:center;gap:9px;margin-top:16px;color:#d3ab6d;font-size:.77rem;text-decoration:none;transition:gap .2s}.hero-link:hover{gap:15px}.hero-caption{position:absolute;z-index:2;right:max(32px,calc((100% - 1240px)/2));bottom:26px;color:#bfb59f;font-size:.56rem;letter-spacing:.18em;display:flex;align-items:center;gap:11px}.hero-caption span:last-child{color:#d0aa6c;margin-left:14px}.caption-line{width:28px;height:1px;background:#bd914b}.roster-index{position:absolute;z-index:2;right:max(32px,calc((100% - 1240px)/2));top:31%;width:190px;border-left:1px solid #c29a5c88;padding-left:18px;color:#ded5c1}.roster-index>span{font:500 2.4rem 'Cormorant Garamond';color:#c9a366}.roster-index i{display:block;width:28px;height:1px;margin:11px 0;background:#bd914b}.roster-index p{margin:0;color:#bfb59f;font-size:.55rem;line-height:1.8;letter-spacing:.15em}
.team-section{padding-top:83px;padding-bottom:96px}.team-heading{display:flex;align-items:end;justify-content:space-between;gap:24px;margin-bottom:31px}.team-heading h2{margin:14px 0 0;color:#e9e1cf;font:500 clamp(2.2rem,4vw,3.7rem)/.95 'Cormorant Garamond',serif;letter-spacing:-.02em}.roster-count{display:inline-flex;align-items:center;gap:9px;padding:0 0 7px;border-bottom:1px solid #bd914b;color:#cfc3aa;font-size:.72rem;white-space:nowrap}.booster-card{display:grid;grid-template-columns:minmax(300px,.85fr) 1.15fr;gap:0;overflow:hidden;border-top:1px solid #bd914b66;border-bottom:1px solid #bd914b66;background:#151b16}.booster-card+.booster-card{margin-top:28px}.uthred-card{border-color:#a94a4266;background:#241817}.uthred-card .booster-info{background:linear-gradient(135deg,#241817,#301a19)}.uthred-card .profile-kicker,.uthred-card .expertise-heading{color:#d98272}.uthred-card .class-line svg,.uthred-card .strength-list li svg{color:#d66b5c}.uthred-card .faction-badge{border-color:#d66b5c;color:#e8a094}.uthred-card .profile-footer{border-color:#a94a424d}.uthred-card:hover{border-color:#d66b5c;background:#2d1a19}.booster-image-wrap{position:relative;min-height:490px;overflow:hidden;background:#151a17}.booster-image{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center 37%;filter:saturate(.83);transition:transform .6s,filter .4s}.uthred-card .booster-image{object-position:center top}.booster-card:hover .booster-image{transform:scale(1.025);filter:saturate(1)}.booster-image-wrap::after{content:'';position:absolute;inset:55% 0 0;background:linear-gradient(transparent,rgba(13,18,14,.75));pointer-events:none}.faction-badge{position:absolute;z-index:1;left:20px;bottom:18px;display:inline-flex;align-items:center;gap:7px;padding:7px 0;border-bottom:1px solid #d0a568;color:#e4cf9c;font-size:.61rem;font-weight:700;letter-spacing:.14em}.booster-info{padding:clamp(26px,5vw,63px);display:flex;flex-direction:column;justify-content:center}.profile-kicker{display:flex;align-items:center;gap:10px;color:#c9a366;font-size:.6rem;font-weight:700;letter-spacing:.16em}.kicker-rule{width:24px;height:1px;background:#bd914b66}.booster-info h3{margin:15px 0 0;color:#eee5d2;font:500 clamp(3.5rem,6vw,5.2rem)/.84 'Cormorant Garamond',serif;letter-spacing:-.03em}.class-line{display:flex;align-items:center;gap:9px;margin:14px 0 21px;color:#d1b77e;font-size:.75rem}.class-line svg{color:#bd914b}.class-line span{width:3px;height:3px;border-radius:50%;background:#8d8b83}.booster-description{max-width:600px;margin:0;color:#bebbad;font-size:.83rem;line-height:1.85}.expertise-heading{display:flex;align-items:center;gap:8px;margin-top:27px;color:#d0a568;font-size:.59rem;font-weight:700;letter-spacing:.15em}.strength-list{list-style:none;display:grid;grid-template-columns:1fr 1fr;gap:11px 20px;margin:15px 0 0;padding:0}.strength-list li{display:flex;align-items:flex-start;gap:8px;color:#dad4c6;font-size:.72rem;line-height:1.5}.strength-list li svg{flex:none;color:#91a483}.profile-footer{display:flex;align-items:center;justify-content:space-between;gap:16px;margin-top:30px;padding-top:18px;border-top:1px solid #ffffff20}.availability{display:flex;align-items:center;gap:7px;color:#aaa99d;font-size:.65rem}.profile-link{flex:none}.roster-note{margin:16px 4px 0;color:#8e8b7e;font-size:.68rem;line-height:1.6}.footer{display:flex;align-items:center;justify-content:space-between;border-top:1px solid #b48c4f3b;padding:20px 0 24px;color:#858478;font-size:.65rem}.footer>a:not(.brand){color:#c0b391;text-decoration:none}.footer .brand{transform:scale(.86);transform-origin:left center}
.booster-filters{display:grid;grid-template-columns:minmax(220px,1.5fr) repeat(3,minmax(130px,1fr));gap:12px;margin:0 0 24px;padding:16px;border:1px solid #bd914b44;background:#141a15}
.booster-search,.booster-filter{min-width:0;min-height:44px;border:1px solid #bd914b44;border-radius:2px;background:#101612;color:#d6cdb9}
.booster-search{display:flex;align-items:center;gap:10px;padding:0 12px}
.booster-search svg{flex:none;color:#c9a366}
.booster-search input{width:100%;min-width:0;border:0;background:transparent;color:#eee5d2;outline:0;font:inherit;font-size:.75rem}
.booster-search input::placeholder{color:#8f9084}
.booster-search:focus-within,.booster-filter:focus-within{border-color:#d0a568}
.booster-filter{display:grid;align-content:center;gap:3px;padding:5px 10px}
.booster-filter span{color:#a99e84;font-size:.55rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase}
.booster-filter select{width:100%;min-width:0;border:0;background:transparent;color:#eee5d2;outline:0;font:inherit;font-size:.7rem}
.booster-filter option{background:#101612;color:#eee5d2}
.booster-filters-clear{grid-column:1/-1;justify-self:end;display:inline-flex;align-items:center;gap:5px;padding:2px 0;border:0;background:transparent;color:#c9a366;font:inherit;font-size:.65rem;cursor:pointer}
.booster-filters-clear:hover{color:#f0d36e}
.booster-filters-clear:focus-visible{outline:2px solid #d0a568;outline-offset:3px}
.booster-filter-empty{margin:0 0 24px;padding:24px;border:1px dashed #bd914b66;color:#cfc3aa;text-align:center;font-size:.8rem}
.booster-pagination{display:flex;align-items:center;justify-content:center;gap:8px;margin:28px 0 12px}
.pagination-step,.pagination-page{min-height:38px;border:1px solid #bd914b55;border-radius:2px;background:#141a15;color:#d4c7ab;font:inherit;font-size:.68rem}
.pagination-step{display:inline-flex;align-items:center;justify-content:center;gap:5px;padding:0 10px}
.pagination-page{width:38px;padding:0}
.pagination-page[aria-current="page"]{border-color:#d0a568;background:#b48c4f;color:#151810}
.pagination-step:hover:not(:disabled),.pagination-page:hover:not([aria-current="page"]){border-color:#d0a568;color:#f0d36e}
.pagination-step:disabled{opacity:.45;cursor:not-allowed}
.pagination-step:focus-visible,.pagination-page:focus-visible{outline:2px solid #d0a568;outline-offset:2px}
.pagination-status{margin:0 6px;color:#aaa491;font-size:.65rem;white-space:nowrap}
@media(max-width:900px){.booster-filters{grid-template-columns:repeat(3,minmax(0,1fr))}.booster-search{grid-column:1/-1}}
@media(max-width:680px){.booster-filters{grid-template-columns:1fr 1fr;gap:8px;padding:12px}.booster-search{grid-column:1/-1}.booster-filter{padding:5px 8px}}
.request-overlay{position:fixed;z-index:20;inset:0;display:grid;place-items:center;padding:20px;background:#050805c9;backdrop-filter:blur(5px);overflow-y:auto}.request-modal{position:relative;width:min(540px,100%);max-height:calc(100vh - 40px);overflow-y:auto;padding:clamp(24px,5vw,40px);border:1px solid #bd914b88;border-radius:3px;background:#171d17;box-shadow:0 25px 80px #000b}.request-close{position:absolute;top:14px;right:14px}.request-modal h2{margin:17px 40px 10px 0;color:#eee5d2;font:500 clamp(2.3rem,5vw,3.4rem)/.9 'Cormorant Garamond',serif;letter-spacing:-.025em}.request-modal h2 em{color:#d0a568;font-style:italic}.request-intro{margin:0 0 23px;color:#b4b4a8;font-size:.79rem;line-height:1.7}.request-form{display:grid;gap:14px}.request-form label{display:grid;gap:7px;color:#ded7c8;font-size:.7rem;font-weight:700}.request-form input,.request-form select,.request-form textarea{box-sizing:border-box;width:100%;min-width:0;border:1px solid #bd914b44;border-radius:2px;background:#101612;color:#eee;padding:11px 12px;outline:none;font:inherit;font-size:.78rem}.request-form input:focus,.request-form select:focus,.request-form textarea:focus{border-color:#d0a568}.request-form select:invalid{color:#888e96}.request-form textarea{resize:vertical;min-height:90px;line-height:1.5}.optional-label{color:#8d9287;font-size:.65rem;font-weight:400}.request-submit{width:100%;min-height:42px}.request-submit:disabled{opacity:.65;cursor:wait}.request-form>small{color:#8d9287;font-size:.65rem;line-height:1.5;text-align:center}.request-feedback{margin:0;padding:10px 12px;border-radius:2px;font-size:.75rem;line-height:1.5}.request-feedback.error{border:1px solid #be626277;background:#a92f2f18;color:#f1abab}.request-feedback.success{border:1px solid #66b98d77;background:#45976718;color:#a8dfbc}
@media(max-width:900px){.desktop-nav{gap:22px;margin-left:18px}.region-pill{display:none}.booster-card{grid-template-columns:minmax(250px,.8fr) 1.2fr}.booster-info{padding:32px}.roster-index{right:30px;width:150px}}
@media(max-width:680px){.container{width:calc(100% - 36px)}.nav-wrap{height:72px}.desktop-nav,.nav-actions>.nav-cta{display:none}.mobile-menu{display:grid;place-items:center;border:0;background:none;cursor:pointer}.mobile-nav{position:absolute;z-index:5;display:grid;gap:0;top:64px;right:0;min-width:190px;padding:7px 14px;background:#161d17;border:1px solid #bd914b66}.mobile-nav a{padding:12px 0;border-bottom:1px solid #ffffff15}.mobile-nav a:last-child{border:0}.boosters-hero{min-height:auto;align-items:flex-start}.boosters-hero-inner{width:calc(100% - 36px);padding:75px 0 120px}.boosters-hero h1{font-size:clamp(3.7rem,16vw,5rem)}.boosters-hero p{max-width:360px;font-size:.85rem}.roster-index{top:auto;right:18px;bottom:58px;width:128px;padding-left:12px}.roster-index>span{font-size:1.8rem}.roster-index p{font-size:.48rem}.hero-caption{right:16px;bottom:20px;font-size:.46rem}.team-section{padding-top:62px;padding-bottom:73px}.team-heading{align-items:flex-start;flex-direction:column;gap:16px}.team-heading h2{font-size:2.85rem}.booster-card{grid-template-columns:1fr}.booster-image-wrap{min-height:0;aspect-ratio:4/3}.booster-info{padding:27px 20px 25px}.booster-info h3{font-size:4rem}.booster-description{font-size:.8rem}.strength-list{grid-template-columns:1fr;gap:8px}.profile-footer{align-items:flex-start;flex-direction:column;gap:14px}.roster-note{font-size:.65rem}.footer{display:grid;grid-template-columns:1fr 1fr;gap:12px}.footer span:nth-child(2){text-align:right}.footer>a:not(.brand){text-align:right}.footer .brand-logo{width:48px;height:40px}.footer .brand{transform:scale(.82)}.request-overlay{padding:10px;align-items:end}.request-modal{max-height:calc(100svh - 20px);padding:27px 20px 22px}.request-form{gap:12px}}
</style>

<style scoped>
.data-consent{display:flex;align-items:flex-start;gap:11px;padding:12px;border:1px solid #bd914b44;background:#101612}
.data-consent-checkbox{width:19px;height:19px;flex:none;display:grid;place-items:center;margin-top:1px;padding:0;border:1px solid #bd914b77;border-radius:2px;background:#171d17;color:#171d17;cursor:pointer}
.data-consent-checkbox[data-state="checked"]{border-color:#d0a568;background:#d0a568}
.data-consent-checkbox:focus-visible{outline:2px solid #d0a568;outline-offset:2px}
.data-consent-checkbox:disabled{cursor:not-allowed;opacity:.6}
.data-consent-copy{display:block!important;gap:0!important;color:#ded7c8!important;font-size:.7rem!important;font-weight:400!important;line-height:1.55;cursor:pointer}
.data-consent-help{margin:-8px 0 0;color:#8d9287;font-size:.65rem;line-height:1.5}
.request-submit:disabled{cursor:not-allowed}
.insanity-card{border-color:#d6b84f;background:#292515}
.insanity-card .booster-info{background:linear-gradient(135deg,#292515,#3a321b)}
.insanity-card .profile-kicker,.insanity-card .expertise-heading{color:#f0d36e}
.insanity-card .class-line,.insanity-card .class-line svg,.insanity-card .strength-list li svg{color:#e4c34d}
.insanity-card .profile-footer{border-color:#d6b84f55}
.insanity-card .faction-badge{border-color:#68b4ff;color:#68b4ff}
.insanity-card .class-line .faction-name{color:#68b4ff}
.insanity-card:hover{border-color:#f0d36e;background:#342d18}
.insanity-card .booster-loading-skeleton :deep(.ui-skeleton){background:#e4c34d24}
.insanity-card .skeleton-footer{border-color:#d6b84f55}
.knario-card{border-color:#64886b;background:#142319}
.knario-card .booster-info{background:linear-gradient(135deg,#142319,#1b3021)}
.knario-card .profile-kicker,.knario-card .expertise-heading{color:#9fc89b}
.knario-card .class-line,.knario-card .class-line svg,.knario-card .strength-list li svg{color:#91b48a}
.knario-card .profile-footer{border-color:#9fc89b38}
.knario-card:hover{border-color:#9fc89b;background:#1a3021}
.knario-card .booster-image{object-position:center top;transform:scale(1.08);transform-origin:center top}
.knario-card:hover .booster-image{transform:scale(1.105)}
.taleguero-card .booster-image{transform:translateX(3.5%) scale(1.08)}
.taleguero-card:hover .booster-image{transform:translateX(3.5%) scale(1.105)}
.taleguero-card .faction-badge{border-color:#e53e4f;color:#e53e4f}
.taleguero-card .class-line .faction-name{color:#e53e4f}

.padre-grombel-card{border-color:#d6d0c3;background:#f0eee6}
.padre-grombel-card .booster-info{background:linear-gradient(135deg,#f5f3eb,#e9e5d9)}
.padre-grombel-card .booster-info h3{color:#292d27}
.padre-grombel-card .profile-kicker,.padre-grombel-card .expertise-heading{color:#657b59}
.padre-grombel-card .class-line,.padre-grombel-card .class-line svg{color:#74664e}
.padre-grombel-card .booster-description{color:#4d5149}
.padre-grombel-card .strength-list li{color:#42473f}
.padre-grombel-card .strength-list li svg{color:#6e8b61}
.padre-grombel-card .profile-footer{border-color:#56664b40}
.padre-grombel-card .availability{color:#60645b}
.padre-grombel-card:hover{border-color:#b9b29f;background:#f5f3eb}
.padre-grombel-card .booster-image{object-position:center 24%}

.booster-image{transition:opacity .25s ease,transform .6s,filter .4s}
.booster-image-loading{opacity:0}
.booster-image-skeleton{position:absolute;inset:0;display:block;width:100%;height:100%;border-radius:0;background:#ffffff0b}
.booster-loading-skeleton{display:grid;gap:14px;min-height:440px;align-content:center}
.booster-loading-skeleton :deep(.ui-skeleton){background:#ffffff16}
.booster-loading-skeleton :deep(.skeleton-kicker){width:82px;height:9px}
.booster-loading-skeleton :deep(.skeleton-title){width:min(72%,260px);height:58px}
.booster-loading-skeleton :deep(.skeleton-meta){width:170px;height:12px}
.skeleton-description,.skeleton-strengths{display:grid;gap:9px}
.skeleton-description :deep(.ui-skeleton){height:9px}
.skeleton-description :deep(.ui-skeleton:nth-child(2)){width:92%}
.skeleton-description :deep(.ui-skeleton:nth-child(3)){width:76%}
.booster-loading-skeleton :deep(.skeleton-section-heading){width:136px;height:10px;margin-top:8px}
.skeleton-strengths{grid-template-columns:1fr 1fr}
.skeleton-strengths :deep(.ui-skeleton){width:90%;height:10px}
.skeleton-footer{display:flex;align-items:center;justify-content:space-between;gap:14px;margin-top:12px;padding-top:18px;border-top:1px solid #ffffff20}
.skeleton-footer :deep(.skeleton-availability){width:130px;height:10px}
.skeleton-footer :deep(.skeleton-button){width:138px;height:38px;border-radius:2px}
.padre-grombel-card .booster-loading-skeleton :deep(.ui-skeleton){background:#d8d4c9}
.padre-grombel-card .skeleton-footer{border-color:#56664b40}

@media(max-width:680px){
  .booster-loading-skeleton{min-height:390px}
  .skeleton-footer{align-items:flex-start;flex-direction:column}
  .skeleton-strengths{grid-template-columns:1fr}
}

@media(prefers-reduced-motion:reduce){
  .booster-loading-skeleton :deep(.ui-skeleton){animation:none}
  .booster-image-skeleton{animation:none}
  .booster-image{transition:none}
}
.faction-crest{width:22px;height:22px;flex:none;object-fit:contain}
.class-line .faction-name{width:auto;height:auto;flex:none;border-radius:0;background:none;white-space:nowrap}
.faction-badge{border-color:#68b4ff;color:#68b4ff}
.uthred-card .faction-badge{border-color:#68b4ff;color:#68b4ff}
.faction-name{color:#68b4ff}
.january-card{border-color:#bd6d91;background:#261820}
.january-card .booster-info{background:linear-gradient(135deg,#261820,#39202e)}
.january-card .profile-kicker,.january-card .expertise-heading{color:#f09abb}
.january-card .class-line,.january-card .class-line svg,.january-card .strength-list li svg{color:#e987ad}
.january-card .class-line .faction-name{color:#e53e4f}
.january-card .faction-badge{border-color:#e53e4f;color:#e53e4f}
.january-card .strength-list li{color:#f0dce5}
.january-card .profile-footer{border-color:#bd6d9166}
.january-card .availability{color:#d9b6c5}
.january-card:hover{border-color:#f09abb;background:#321d2a}
.january-card .booster-loading-skeleton :deep(.ui-skeleton){background:#f09abb2b}
.january-card .skeleton-footer{border-color:#bd6d9166}
.january-card .booster-image{object-position:center top;transform:scale(1.12);transform-origin:center top}
.january-card:hover .booster-image{transform:scale(1.15)}
</style>
