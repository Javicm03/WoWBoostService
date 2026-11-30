<script setup lang="ts">
import { ArrowRight, Check, ChevronDown, Menu, ShieldCheck, Sparkles, Swords, X } from 'lucide-vue-next'

const menuOpen = ref(false)
const config = useRuntimeConfig()
const requestModalOpen = ref(false)
const requestSending = ref(false)
const requestError = ref('')
const requestSuccess = ref('')
const request = ref({ name: '', email: '', service: '', details: '' })
const availableServices = [
  'Mejora en JcJ', 'Ayuda en bandas', 'Ayuda en mazmorras', 'Subida de nivel',
  'Servicios de oro', 'Mejora de profesiones', 'Mejora de equipo',
  'Mejora de reputación', 'Obtención de monturas',
]

function openRequestModal() {
  requestModalOpen.value = true
  requestError.value = ''
  requestSuccess.value = ''
}
useHead({
  title: 'Boosters | Azeroth Boosters',
  meta: [{ name: 'description', content: 'Conoce al equipo de boosters de Azeroth Boosters.' }],
})

const strengths = [
  'Minería e ingeniería al máximo nivel',
  'Profesiones secundarias desarrolladas',
  'Conocimiento de WoW Classic y Retail',
]

async function submitBoostRequest() {
  if (requestSending.value) return
  requestSending.value = true
  requestError.value = ''
  requestSuccess.value = ''
  const cleanName = request.value.name.trim()
  const cleanEmail = request.value.email.trim()
  if (cleanName.length < 2) {
    requestError.value = 'Escribe tu nombre para que Insanity sepa a quién responder.'
    requestSending.value = false
    return
  }
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(cleanEmail)) {
    requestError.value = 'Escribe un correo válido, por ejemplo nombre@gmail.com.'
    requestSending.value = false
    return
  }
  if (!request.value.service) {
    requestError.value = 'Selecciona el servicio que te interesa.'
    requestSending.value = false
    return
  }
  try {
    const result = await $fetch<{ message: string }>(`${config.public.apiBase}/api/boosters/contact`, {
      method: 'POST',
      body: { ...request.value, name: cleanName, email: cleanEmail },
    })
    requestSuccess.value = `Correo enviado correctamente. ${result.message}`
  } catch (error: any) {
    const detail = error?.data?.detail
    if (typeof detail === 'string') requestError.value = detail
    else if (error?.statusCode === 422) requestError.value = 'Revisa tu nombre, correo y el servicio seleccionado.'
    else if (error?.statusCode === 400) requestError.value = 'Revisa los datos del formulario e inténtalo de nuevo.'
    else requestError.value = 'No se pudo conectar con la API o el navegador bloqueó la petición. Comprueba el backend e inténtalo de nuevo.'
  } finally {
    requestSending.value = false
  }
}
</script>

<template>
  <div class="site-shell boosters-page">
    <header class="container nav-wrap">
      <NuxtLink to="/" class="brand" aria-label="Azeroth Boosters, página principal">
        <img class="brand-logo" src="/images/azeroth-boosters-logo.png" alt="" />
        <span>AZEROTH<span class="brand-sub">BOOSTERS</span></span>
      </NuxtLink>
      <nav class="desktop-nav" aria-label="Navegación principal">
        <NuxtLink to="/#servicios">Servicios <ChevronDown :size="13" /></NuxtLink>
        <NuxtLink to="/boosters" aria-current="page" class="active">Boosters</NuxtLink>
      </nav>
      <div class="nav-actions">
        <span class="region-pill"><span class="online-dot" /> EU · Online</span>
        <NuxtLink to="/#inicio" class="nav-cta">Hablar con el asistente <ArrowRight :size="15" /></NuxtLink>
        <button class="mobile-menu" @click="menuOpen = !menuOpen" aria-label="Abrir menú">
          <component :is="menuOpen ? X : Menu" />
        </button>
      </div>
      <nav v-if="menuOpen" class="mobile-nav" aria-label="Navegación móvil">
        <NuxtLink to="/#servicios" @click="menuOpen = false">Servicios</NuxtLink>
        <NuxtLink to="/boosters" @click="menuOpen = false">Boosters</NuxtLink>
      </nav>
    </header>

    <main>
      <section class="hero boosters-hero">
        <div class="boosters-hero-inner">
          <div class="eyebrow"><span class="eyebrow-line" /> EL EQUIPO DETRÁS DE CADA AVENTURA</div>
          <h1>Conoce a tus<br /><em>Boosters.</em></h1>
          <p>Jugadores que conocen Azeroth y están listos para ayudarte a avanzar, mazmorra a mazmorra.</p>
          <NuxtLink to="/#servicios" class="hero-link">Descubrir servicios <ArrowRight :size="16" /></NuxtLink>
        </div>
        <div class="hero-caption"><span class="caption-line" /> NUESTRO EQUIPO <span>01 / 01</span></div>
      </section>

      <section class="team-section container">
        <div class="team-heading">
          <div>
            <div class="eyebrow">UN EQUIPO CON EXPERIENCIA</div>
            <h2>La persona detrás del <em>personaje.</em></h2>
          </div>
          <span class="roster-count"><span class="online-dot" /> 1 booster</span>
        </div>

        <article class="booster-card glass">
          <div class="booster-image-wrap">
            <img class="booster-image" src="/team/insanity.png" alt="Insanity, pícaro gnomo de la Alianza con dos dagas" />
            <span class="faction-badge"><ShieldCheck :size="15" /> ALIANZA</span>
          </div>
          <div class="booster-info">
            <div class="profile-kicker"><span class="online-dot" /> BOOSTER · PÍCARO</div>
            <h3>Insanity</h3>
            <p class="class-line"><Swords :size="16" /> Gnomo pícaro <span /> Alianza</p>
            <p class="booster-description">
              Especialista en servicios de boost, con minería e ingeniería al máximo nivel y todas las profesiones secundarias desarrolladas para echar una mano cuando haga falta. Tiene amplio conocimiento de WoW Classic y Retail y adapta cada servicio a lo que necesita el jugador. Amplio conocimiento de clase y mazmorras, con experiencia en raids y contenido de alto nivel.
            </p>
            <div class="expertise-heading"><Sparkles :size="15" /> ESPECIALIDADES</div>
            <ul class="strength-list">
              <li v-for="strength in strengths" :key="strength"><Check :size="15" /> {{ strength }}</li>
            </ul>
            <div class="profile-footer">
              <span class="availability"><span class="online-dot" /> Disponible para nuevas aventuras</span>
              <button class="profile-link" type="button" @click="openRequestModal">Solicitar un boost <ArrowRight :size="15" /></button>
            </div>
          </div>
        </article>

        <p class="roster-note">El precio y la disponibilidad de cada servicio se confirman con el equipo antes de empezar.</p>
      </section>
    </main>

    <footer class="container footer">
      <NuxtLink to="/" class="brand">
        <img class="brand-logo brand-logo-footer" src="/images/azeroth-boosters-logo.png" alt="" />
        <span>AZEROTH<span class="brand-sub">BOOSTERS</span></span>
      </NuxtLink>
      <span>Proyecto académico · Servicios y precios ficticios</span>
      <NuxtLink to="/#seguridad">Privacidad y confianza</NuxtLink>
      <span>© 2026 Azeroth Boosters</span>
    </footer>

    <div v-if="requestModalOpen" class="request-overlay" @click.self="requestModalOpen = false">
      <section class="request-modal" role="dialog" aria-modal="true" aria-labelledby="request-title">
        <button class="request-close" type="button" aria-label="Cerrar formulario" @click="requestModalOpen = false"><X :size="20" /></button>
        <div class="eyebrow"><span class="eyebrow-line" /> CONTACTA CON INSANITY</div>
        <h2 id="request-title">Cuéntanos qué <em>necesitas.</em></h2>
        <p class="request-intro">Prepararemos un correo con los detalles del servicio para que Insanity pueda responderte. No compartas contraseñas ni datos de acceso.</p>
        <form class="request-form" novalidate @submit.prevent="submitBoostRequest">
          <label>Tu nombre<input v-model="request.name" minlength="2" maxlength="100" autocomplete="name" placeholder="Nombre" /></label>
          <label>Tu correo electrónico<input v-model="request.email" type="email" maxlength="254" autocomplete="email" placeholder="nombre@ejemplo.com" /></label>
          <label>Servicio que te interesa<select v-model="request.service"><option disabled value="">Selecciona un servicio</option><option v-for="service in availableServices" :key="service" :value="service">{{ service }}</option></select></label>
          <label>Detalles para Insanity <span class="optional-label">Opcional</span><textarea v-model="request.details" maxlength="1200" rows="4" placeholder="Cuéntanos tu objetivo, personaje, presupuesto aproximado o disponibilidad…" /></label>
          <p v-if="requestError" class="request-feedback error" role="alert">{{ requestError }}</p>
          <p v-if="requestSuccess" class="request-feedback success" role="status">{{ requestSuccess }}</p>
          <button class="request-submit" type="submit" :disabled="requestSending || !!requestSuccess">{{ requestSending ? 'Enviando solicitud…' : requestSuccess ? 'Solicitud enviada' : 'Enviar solicitud a Insanity' }} <ArrowRight v-if="!requestSending" :size="16" /></button>
          <small>El precio, la disponibilidad y cualquier reserva se confirman con el booster.</small>
        </form>
      </section>
    </div>
  </div>
</template>

<style scoped>
.nav-wrap { height:82px;display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid rgba(222,199,143,.1);position:relative;z-index:4; }
.brand { display:flex;align-items:center;gap:10px;color:#ede5d0;font:800 .82rem 'Manrope',sans-serif;letter-spacing:.17em;text-decoration:none; }
.brand-logo { display:block;width:68px;height:58px;object-fit:contain;flex:none;filter:drop-shadow(0 4px 10px rgba(0,0,0,.42)); }
.brand-logo-footer { width:56px;height:48px; }
.brand-sub { display:block;font-size:.52rem;letter-spacing:.31em;color:#a49c89;margin-top:2px; }
.desktop-nav { display:flex;gap:34px;margin-left:40px; }
.desktop-nav a,.mobile-nav a { display:flex;align-items:center;gap:6px;color:#aaa99f;text-decoration:none;font-size:.86rem;transition:color .2s; }
.desktop-nav a:hover,.desktop-nav a.active,.mobile-nav a:hover { color:#f0bf55; }
.nav-actions { display:flex;align-items:center;gap:18px; }
.region-pill { color:#aaa99f;font-size:.75rem;display:flex;align-items:center;gap:7px; }
.online-dot { width:7px;height:7px;border-radius:50%;background:#67bb86;box-shadow:0 0 9px #67bb8680;display:inline-block; }
.nav-cta,.profile-link,.hero-link { display:inline-flex;align-items:center;justify-content:center;gap:9px;text-decoration:none;font-weight:700;transition:transform .2s,background .2s; }
.nav-cta { padding:11px 15px;border-radius:999px;color:#24180c;background:#e9b54a;font-size:.75rem; }
.nav-cta:hover,.profile-link:hover { transform:translateY(-2px);background:#ffdc89; }
.mobile-menu,.mobile-nav { display:none; }
.boosters-hero { display:flex;align-items:center; }
.boosters-hero-inner { position:relative;z-index:2;width:min(1160px,calc(100% - 40px));margin:0 auto;padding:70px 0 105px; }
.boosters-hero h1 { margin:22px 0 17px;color:#f4efe4;font:600 clamp(3.6rem,8vw,6.5rem)/.98 'Manrope',sans-serif;letter-spacing:-.065em; }
.boosters-hero h1 em,.team-heading h2 em { color:#f0bf55;font-style:normal; }
.boosters-hero p { max-width:470px;color:#d0d0ce;font-size:1rem;line-height:1.8; }
.hero-link { margin-top:17px;padding:12px 0;color:#f3c967;font-size:.88rem; }
.hero-link:hover { transform:translateX(3px); }
.hero-caption { position:absolute;z-index:2;right:max(20px,calc((100% - 1160px)/2));bottom:35px;color:#c8bc9d;font-size:.64rem;letter-spacing:.18em;display:flex;align-items:center;gap:11px; }
.hero-caption span:last-child { color:#c0b18b;margin-left:16px; }
.caption-line { width:30px;height:1px;background:#e9b54a; }
.team-section { padding-top:84px;padding-bottom:105px; }
.team-heading { display:flex;align-items:end;justify-content:space-between;gap:24px;margin-bottom:28px; }
.team-heading h2 { margin:12px 0 0;color:#ece6d8;font:600 clamp(1.8rem,4vw,2.7rem)/1.1 'Manrope',sans-serif;letter-spacing:-.045em; }
.roster-count { display:inline-flex;align-items:center;gap:8px;padding:9px 13px;border:1px solid rgba(233,181,74,.2);border-radius:999px;color:#d0c5a9;background:rgba(255,255,255,.025);font-size:.76rem;white-space:nowrap; }
.booster-card { display:grid;grid-template-columns:minmax(280px,.88fr) 1.12fr;gap:0;overflow:hidden;padding:12px;border-radius:24px;background:linear-gradient(135deg,rgba(12,22,32,.94),rgba(17,24,34,.9));border-color:rgba(226,181,89,.2);box-shadow:0 28px 90px rgba(0,0,0,.22); }
.booster-image-wrap { position:relative;min-height:390px;overflow:hidden;border-radius:17px;background:#111923; }
.booster-image { position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center 40%;transition:transform .5s ease; }
.booster-card:hover .booster-image { transform:scale(1.025); }
.booster-image-wrap::after { content:'';position:absolute;inset:45% 0 0;background:linear-gradient(transparent,rgba(8,13,20,.46));pointer-events:none; }
.faction-badge { position:absolute;z-index:1;left:16px;bottom:16px;display:inline-flex;align-items:center;gap:7px;padding:8px 11px;border:1px solid rgba(243,201,103,.28);border-radius:999px;color:#f1d28a;background:rgba(9,15,22,.76);backdrop-filter:blur(10px);font-size:.65rem;font-weight:800;letter-spacing:.12em; }
.booster-info { padding:clamp(25px,4vw,48px);display:flex;flex-direction:column;justify-content:center; }
.profile-kicker { display:flex;align-items:center;gap:8px;color:#e1bd6b;font-size:.67rem;font-weight:800;letter-spacing:.16em; }
.booster-info h3 { margin:14px 0 4px;color:#f2ead9;font:700 clamp(2.3rem,5vw,3.4rem)/1 'Manrope',sans-serif;letter-spacing:-.06em; }
.class-line { display:flex;align-items:center;gap:8px;margin:10px 0 19px;color:#cfb77d;font-size:.84rem; }
.class-line svg { color:#e9b54a; }
.class-line span { width:4px;height:4px;border-radius:50%;background:#8d8b83; }
.booster-description { margin:0;color:#b9bec3;font-size:.9rem;line-height:1.8; }
.expertise-heading { display:flex;align-items:center;gap:8px;margin-top:25px;color:#eac15d;font-size:.65rem;font-weight:800;letter-spacing:.15em; }
.strength-list { list-style:none;display:grid;gap:10px;margin:14px 0 0;padding:0; }
.strength-list li { display:flex;align-items:center;gap:9px;color:#d8d8d3;font-size:.82rem; }
.strength-list li svg { flex:none;color:#7fc99b; }
.profile-footer { display:flex;align-items:center;justify-content:space-between;gap:16px;margin-top:28px;padding-top:20px;border-top:1px solid rgba(255,255,255,.09); }
.availability { display:flex;align-items:center;gap:7px;color:#9fa8aa;font-size:.7rem; }
.profile-link { flex:none;padding:11px 14px;border:0;border-radius:999px;color:#24180c;background:#e9b54a;font-size:.74rem;cursor:pointer; }
.roster-note { margin:16px 4px 0;color:#7e8890;font-size:.72rem;line-height:1.6; }
.footer { display:flex;align-items:center;justify-content:space-between;border-top:1px solid rgba(223,196,128,.12);padding:22px 0 27px;color:#777a83;font-size:.69rem; }
.footer>a:not(.brand) { color:#a9a396;text-decoration:none; }
.footer .brand { transform:scale(.84);transform-origin:left center; }
.request-overlay { position:fixed;z-index:20;inset:0;display:grid;place-items:center;padding:20px;background:rgba(4,7,12,.78);backdrop-filter:blur(7px);overflow-y:auto; }
.request-modal { position:relative;width:min(540px,100%);max-height:calc(100vh - 40px);overflow-y:auto;padding:clamp(24px,5vw,40px);border:1px solid rgba(226,181,89,.24);border-radius:22px;background:linear-gradient(145deg,#18212b,#111821);box-shadow:0 30px 100px #0009; }
.request-close { position:absolute;top:18px;right:18px;display:grid;place-items:center;width:36px;height:36px;border:1px solid #ffffff18;border-radius:50%;background:#ffffff08;color:#c6c9c9;cursor:pointer; }
.request-modal h2 { margin:14px 40px 10px 0;color:#f2ead9;font:650 clamp(1.8rem,5vw,2.5rem)/1.08 'Manrope',sans-serif;letter-spacing:-.05em; }
.request-modal h2 em { color:#f0bf55;font-style:normal; }
.request-intro { margin:0 0 23px;color:#aeb5bb;font-size:.83rem;line-height:1.7; }
.request-form { display:grid;gap:14px; }
.request-form label { display:grid;gap:7px;color:#d9d7d1;font-size:.74rem;font-weight:700; }
.request-form input,.request-form select,.request-form textarea { box-sizing:border-box;width:100%;min-width:0;border:1px solid rgba(221,172,76,.2);border-radius:10px;background:#10161e;color:#eee;padding:11px 12px;outline:none;font:inherit;font-size:.8rem; }
.request-form input:focus,.request-form select:focus,.request-form textarea:focus { border-color:rgba(246,193,84,.58); }
.request-form select:invalid { color:#888e96; }
.request-form textarea { resize:vertical;min-height:90px;line-height:1.5; }
.optional-label { color:#828b91;font-size:.67rem;font-weight:400; }
.request-submit { display:flex;align-items:center;justify-content:center;gap:9px;min-height:44px;border:0;border-radius:999px;background:#e9b54a;color:#24180c;font-size:.78rem;font-weight:800;cursor:pointer; }
.request-submit:disabled { opacity:.65;cursor:wait; }
.request-form>small { color:#828b91;font-size:.67rem;line-height:1.5;text-align:center; }
.request-feedback { margin:0;padding:10px 12px;border-radius:9px;font-size:.77rem;line-height:1.5; }
.request-feedback.error { border:1px solid #be62624d;background:#a92f2f18;color:#f1abab; }
.request-feedback.success { border:1px solid #66b98d55;background:#45976718;color:#a8dfbc; }
@media(max-width:900px) { .desktop-nav { gap:20px;margin-left:0; }.region-pill { display:none; }.booster-card { grid-template-columns:minmax(250px,.85fr) 1.15fr; }.booster-info { padding:30px; } }
@media(max-width:680px) { .container { width:calc(100% - 32px); }.nav-wrap { height:70px; }.desktop-nav,.nav-actions>.nav-cta { display:none; }.mobile-menu { display:grid;place-items:center;background:none;border:0;color:#ddd;cursor:pointer; }.mobile-nav { position:absolute;z-index:5;display:grid;gap:17px;top:64px;right:0;padding:18px;background:#171a23;border:1px solid #393735;border-radius:13px;min-width:180px; }.boosters-hero { min-height:calc(100svh - 70px); }.boosters-hero-inner { width:calc(100% - 32px);padding:65px 0 100px; }.boosters-hero h1 { font-size:clamp(3.25rem,15vw,4.6rem); }.boosters-hero p { max-width:380px;font-size:.91rem; }.hero-caption { right:16px;bottom:25px; }.team-section { padding-top:62px;padding-bottom:75px; }.team-heading { align-items:start;flex-direction:column;gap:16px; }.booster-card { grid-template-columns:1fr;padding:9px;border-radius:19px; }.booster-image-wrap { min-height:0;aspect-ratio:4/3; }.booster-info { padding:24px 18px 20px; }.booster-info h3 { font-size:2.6rem; }.booster-description { font-size:.85rem; }.profile-footer { align-items:flex-start;flex-direction:column; }.footer { display:grid;grid-template-columns:1fr 1fr;gap:13px; }.footer span:nth-child(2) { text-align:right; }.footer>a:not(.brand) { text-align:right; }.footer .brand-logo { width:50px;height:42px; }.footer .brand { transform:scale(.84); }.request-overlay{padding:10px;align-items:end}.request-modal{max-height:calc(100svh - 20px);padding:27px 20px 22px;border-radius:20px 20px 12px 12px}.request-form{gap:12px} }
</style>
