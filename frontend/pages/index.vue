<script setup lang="ts">
import { ArrowDown, ArrowRight, Check, ChevronDown, CircleHelp, Compass, Crown, Menu, MessageCircle, ShieldCheck, Sparkles, Swords, X } from 'lucide-vue-next'

const config = useRuntimeConfig()
const route = useRoute()
const menuOpen = ref(false)
const chatOpen = ref(false)
const draft = ref('')
const messageInput = ref<HTMLTextAreaElement | null>(null)
const loading = ref(false)
const sessionId = ref<string>()
const messages = ref<{ role: 'assistant' | 'user'; content: string; draft?: boolean }[]>([
  { role: 'assistant', content: '¡Bienvenido, aventurero! Cuéntame qué objetivo tienes en WoW Forever y te ayudaré a encontrar el tipo de apoyo adecuado. ¿Qué te gustaría conseguir?' },
])
const quickPrompts = ['Quiero ayuda con una mazmorra', 'Busco coaching para mejorar', 'Tengo un presupuesto concreto']
const services = [
  { icon: Swords, title: 'Progreso PvE', text: 'Acompañamiento para avanzar en mazmorras y objetivos de temporada.', tag: 'Juega en equipo' },
  { icon: Compass, title: 'Coaching', text: 'Aprende estrategias y mejora tu juego con orientación personalizada.', tag: 'Aprende jugando' },
  { icon: Crown, title: 'Plan a tu medida', text: 'Cuéntanos tu meta, tu región y tu presupuesto para valorar opciones.', tag: 'Propuesta personal' },
]

function resizeMessageInput() {
  const input = messageInput.value
  if (!input) return
  const maxHeight = 144
  input.style.height = 'auto'
  input.style.height = `${Math.min(input.scrollHeight, maxHeight)}px`
  input.style.overflowY = input.scrollHeight > maxHeight ? 'auto' : 'hidden'
}

async function sendMessage(text = draft.value) {
  const clean = text.trim()
  if (!clean || loading.value) return
  messages.value.push({ role: 'user', content: clean })
  draft.value = ''
  await nextTick()
  resizeMessageInput()
  loading.value = true
  try {
    const previous = messages.value.slice(0, -1).map(({ role, content }) => ({ role, content }))
    const result = await $fetch<{ reply: string; draft_created: boolean; session_id: string }>(`${config.public.apiBase}/api/chat`, {
      method: 'POST', body: { message: clean, history: previous, session_id: sessionId.value },
    })
    sessionId.value = result.session_id
    messages.value.push({ role: 'assistant', content: result.reply, draft: result.draft_created })
  } catch (error: any) {
    const message = error?.data?.detail || 'No he podido conectar con el asistente. Comprueba que la API de Python esté iniciada.'
    messages.value.push({ role: 'assistant', content: message })
  } finally { loading.value = false }
}

function openChat(prompt?: string) {
  chatOpen.value = true
  if (prompt) nextTick(() => sendMessage(prompt))
}

function prepareServiceMessage(service: unknown) {
  if (typeof service !== 'string' || !service) return
  draft.value = `Hola, me interesa el servicio de ${service}. ¿Podrías orientarme sobre las opciones y el precio estimado?`
  chatOpen.value = true
  nextTick(resizeMessageInput)
}

onMounted(() => prepareServiceMessage(route.query.servicio))
watch(() => route.query.servicio, prepareServiceMessage)
function openChatFromNavigation(value: unknown) {
  if (value === 'abrir') openChat()
}
onMounted(() => openChatFromNavigation(route.query.asistente))
watch(() => route.query.asistente, openChatFromNavigation)
</script>

<template>
  <div class="site-shell">
    <header class="container nav-wrap">
      <a href="#inicio" class="brand"><img class="brand-logo" src="/images/azeroth-boosters-logo.png" alt="" /><span>AZEROTH<span class="brand-sub">BOOSTERS</span></span></a>
      <nav class="desktop-nav"><NuxtLink to="/servicios">Servicios <ChevronDown :size="13" /></NuxtLink><NuxtLink to="/boosters">Boosters</NuxtLink></nav>
      <div class="nav-actions"><span class="region-pill"><span class="online-dot" /> EU · Online</span><UiButton size="sm" @click="openChat()">Hablar con el asistente <ArrowRight :size="15" /></UiButton><button class="mobile-menu" @click="menuOpen = !menuOpen" aria-label="Abrir menú"><component :is="menuOpen ? X : Menu" /></button></div>
      <nav v-if="menuOpen" class="mobile-nav"><NuxtLink to="/servicios" @click="menuOpen=false">Servicios</NuxtLink><NuxtLink to="/boosters" @click="menuOpen=false">Boosters</NuxtLink></nav>
    </header>

    <main>
      <section id="inicio" class="hero">
        <div class="hero-content">
          <div class="eyebrow"><span class="eyebrow-line" /> TU PRÓXIMA AVENTURA EMPIEZA AQUÍ</div>
          <h1>El camino a tu<br><em>próximo objetivo</em><br>empieza contigo.</h1>
          <p class="hero-copy">Cuéntanos qué quieres lograr en WoW Forever. Nuestro asistente te ayudará a definir una propuesta que encaje con tu estilo y presupuesto.</p>
          <div class="hero-ctas"><UiButton @click="openChat()">Cuéntame qué necesitas <ArrowRight :size="17" /></UiButton><NuxtLink class="text-link" to="/servicios">Explorar servicios <ArrowDown :size="15" /></NuxtLink></div>
          <div class="hero-trust"><div class="avatar-stack"><span>✦</span><span>⚔</span><span>✧</span></div><div><strong>Tu aventura, a tu ritmo</strong><small>Opciones cooperativas y coaching</small></div><span class="trust-divider" /><div><ShieldCheck :size="19" class="gold" /><small>Revisión humana</small></div></div>
        </div>
        <div class="hero-caption"><span class="caption-line" /> AZEROTH TE ESPERA <span>01 / 03</span></div>
      </section>

      <section class="stats container"><div><strong>100%</strong><span>Propuesta adaptada a ti</span></div><i /><div><strong>Sin compromiso</strong><span>La solicitud queda pendiente de revisión</span></div><i /><div><strong>Siempre tú</strong><span>Tú juegas, tú decides</span></div></section>

      <section id="servicios" class="section container">
        <div class="section-heading"><div><div class="eyebrow">ENCUENTRA TU SENDERO</div><h2>¿Qué aventura tienes<br>en mente?</h2></div><p>Cada jugador tiene una meta distinta. Empezamos por escucharte y buscamos contigo una forma de avanzar.</p></div>
        <div class="service-grid"><UiCard v-for="(service, i) in services" :key="service.title" class="service-card"><div class="service-top"><span class="service-icon"><component :is="service.icon" :size="20" /></span><span class="service-number">0{{ i + 1 }}</span></div><div class="service-tag">{{ service.tag }}</div><h3>{{ service.title }}</h3><p>{{ service.text }}</p><button class="card-link" @click="openChat(`Quiero saber más sobre ${service.title.toLowerCase()}`)">Explorar opción <ArrowRight :size="15" /></button></UiCard></div>
      </section>

      <section id="como-funciona" class="journey-section"><div class="container journey"><div class="journey-copy"><div class="eyebrow">SENCILLO, PERSONAL, TUYO</div><h2>De tu idea a un<br><em>plan de aventura.</em></h2><p>Una conversación breve nos ayuda a entender qué buscas. Sin formularios eternos ni decisiones a ciegas.</p><UiButton variant="outline" @click="openChat()">Empezar conversación <ArrowRight :size="16" /></UiButton></div><div class="steps"><div class="step"><span>01</span><div><h3>Nos cuentas tu objetivo</h3><p>¿Una mazmorra, mejorar tu juego o algo diferente?</p></div><Check :size="17" /></div><div class="step"><span>02</span><div><h3>Ajustamos la propuesta</h3><p>Vemos presupuesto, región y cómo prefieres jugar.</p></div><Check :size="17" /></div><div class="step"><span>03</span><div><h3>El equipo la revisa</h3><p>Un borrador queda pendiente de confirmación humana.</p></div><Check :size="17" /></div></div></div></section>

      <section id="seguridad" class="trust-section container"><div class="trust-card"><span class="trust-emblem"><ShieldCheck :size="27" /></span><div><div class="eyebrow">TU CUENTA, TU TRANQUILIDAD</div><h2>La aventura es tuya.<br><em>Las decisiones también.</em></h2><p>El asistente nunca pide la contraseña ni confirma una compra. Cuando tu petición está clara, registra una solicitud para revisión humana; el equipo confirma precio y disponibilidad contigo.</p></div><ul><li><Check :size="15" /> Sin contraseñas ni códigos</li><li><Check :size="15" /> Contacto solo si lo facilitas</li><li><Check :size="15" /> Ninguna reserva automática</li></ul></div></section>

      <section class="final-cta container"><div class="eyebrow">¿LISTO PARA EL SIGUIENTE PASO?</div><h2>Cuéntanos tu objetivo.<br><em>El resto lo vemos juntos.</em></h2><UiButton @click="openChat()">Empezar ahora <MessageCircle :size="17" /></UiButton><small>Sin compromiso · Conversación en español</small></section>
    </main>

    <footer class="container footer"><a href="#inicio" class="brand"><img class="brand-logo brand-logo-footer" src="/images/azeroth-boosters-logo.png" alt="" /><span>AZEROTH<span class="brand-sub">BOOSTERS</span></span></a><span>Proyecto académico · Servicios y precios ficticios</span><a href="#seguridad">Privacidad y confianza</a><span>© 2026 Azeroth Boosters</span></footer>

    <button v-if="!chatOpen" class="chat-fab" aria-label="Abrir asistente" @click="openChat()"><MessageCircle :size="20" /><span>¿En qué aventura te ayudamos?</span></button>
    <div v-if="chatOpen" class="chat-overlay" @click.self="chatOpen=false">
      <section class="chat-panel glass" aria-label="Asistente Azeroth Boosters">
        <header class="chat-header"><span class="chat-avatar"><Sparkles :size="17" /></span><div><strong>Guía de Azeroth</strong><small><span class="online-dot" /> Asistente de aventuras</small></div><button class="chat-close" @click="chatOpen=false" aria-label="Cerrar chat"><X :size="19" /></button></header>
        <div class="chat-context"><ShieldCheck :size="14" /> Nunca te pediremos la contraseña de tu cuenta.</div>
        <div class="chat-scroll chat-messages" aria-live="polite">
          <div v-for="(message, index) in messages" :key="index" class="message-row" :class="message.role">
            <div class="message-bubble">{{ message.content }}<div v-if="message.draft" class="draft-note"><Check :size="14" /> Borrador guardado para revisión</div></div>
          </div>
          <div v-if="loading" class="message-row assistant"><div class="message-bubble typing"><i /><i /><i /></div></div>
          <div v-if="messages.length === 1" class="quick-prompts"><button v-for="prompt in quickPrompts" :key="prompt" @click="sendMessage(prompt)">{{ prompt }} <ArrowRight :size="13" /></button></div>
        </div>
        <form class="chat-input-wrap" @submit.prevent="sendMessage()"><textarea ref="messageInput" v-model="draft" rows="1" placeholder="Escribe tu objetivo…" :disabled="loading" aria-label="Tu mensaje" @input="resizeMessageInput" @keydown.enter.exact.prevent="sendMessage()" /><button type="submit" :disabled="!draft.trim() || loading" aria-label="Enviar mensaje"><ArrowRight :size="17" /></button><small>Enter para enviar · Mayús + Enter para una nueva línea</small></form>
      </section>
    </div>
  </div>
</template>

<style scoped>
.nav-wrap { height:82px; display:flex; align-items:center; justify-content:space-between; border-bottom:1px solid rgba(95,172,203,.1); position:relative; z-index:4; }
.brand { display:flex; align-items:center; gap:10px; color:#ede5d0; font:800 .82rem 'Manrope',sans-serif; letter-spacing:.17em; text-decoration:none; }.brand-logo { display:block;width:68px;height:58px;object-fit:contain;flex:none;filter:drop-shadow(0 4px 10px rgba(0,0,0,.42)); }.brand-logo-footer { width:56px;height:48px; }.brand-sub { display:block; font-size:.52rem; letter-spacing:.31em; color:#a49c89; margin-top:2px; }
.desktop-nav { display:flex; gap:36px; margin-left:70px; }.desktop-nav a,.mobile-nav a { display:flex; align-items:center; gap:5px; color:#aaa99f; text-decoration:none; font-size:.86rem; transition:.2s; }.desktop-nav a:hover,.mobile-nav a:hover { color:#9bebf9; }
.nav-actions { display:flex; align-items:center; gap:18px; }.region-pill { color:#aaa99f;font-size:.75rem;display:flex;align-items:center;gap:7px; }.online-dot { width:7px;height:7px;border-radius:50%;background:#67bb86;box-shadow:0 0 9px #67bb8680;display:inline-block; }.mobile-menu,.mobile-nav { display:none; }
.hero { display:flex;align-items:center; }.hero-content { position:relative; z-index:2; width:min(660px,57%); margin-left:max(20px,calc((100% - 1160px)/2)); padding:60px 0 90px; }.eyebrow { display:flex; align-items:center; gap:10px; }.eyebrow-line { width:27px;height:1px;background:#65cce7; }.hero h1 { margin:23px 0 20px; font-size:clamp(3.2rem,6vw,5.15rem); line-height:1.04; letter-spacing:-.06em; color:#eee8d9; font-weight:600; }.hero h1 em,.journey h2 em,.trust-card h2 em,.final-cta h2 em { color:#70d5eb;font-style:normal; }.hero-copy { max-width:475px;color:#a7a8ad;font-size:1rem;line-height:1.8; }.hero-ctas { display:flex; align-items:center; gap:25px; margin-top:29px; }.text-link { display:flex; gap:9px;align-items:center;color:#ded7c6;text-decoration:none;font-size:.88rem; }.hero-trust { display:flex;align-items:center;gap:13px;margin-top:48px;color:#c4c0b6; }.hero-trust>div:nth-child(2) strong { display:block;font-size:.78rem;color:#e1dbca; }.hero-trust small { display:block;font-size:.69rem;color:#898c94;margin-top:3px; }.avatar-stack { display:flex; }.avatar-stack span { width:29px;height:29px;border-radius:50%;display:grid;place-items:center;margin-right:-7px;border:2px solid #11131b;color:#82dff0;background:linear-gradient(145deg,#535d67,#222735);font-size:.8rem; }.trust-divider { width:1px;height:30px;background:rgba(255,255,255,.15);margin:0 5px 0 10px; }.hero-caption { position:absolute;z-index:2;right:max(20px,calc((100% - 1160px)/2));bottom:35px;color:#9c9786;font-size:.64rem;letter-spacing:.18em;display:flex;align-items:center;gap:11px; }.hero-caption span:last-child { color:#656772;margin-left:16px; }.caption-line { width:30px;height:1px;background:#65cce7; }
.stats { display:flex;align-items:center;justify-content:center;gap:60px;border-top:1px solid rgba(90,174,205,.12);border-bottom:1px solid rgba(90,174,205,.12);padding:23px 0; }.stats div { display:flex;align-items:baseline;gap:12px; }.stats strong { color:#76d9ed;font:700 1rem 'Manrope'; }.stats span { color:#92939a;font-size:.76rem; }.stats i { height:25px;width:1px;background:rgba(255,255,255,.12); }
.section { padding-top:107px;padding-bottom:107px; }.section-heading { display:flex;align-items:end;justify-content:space-between;margin-bottom:37px; }.section-heading h2,.journey h2,.trust-card h2,.final-cta h2 { color:#e9e4d7;font-size:2.5rem;line-height:1.17;letter-spacing:-.045em;margin:16px 0 0; }.section-heading>p { max-width:385px;color:#92949d;line-height:1.7;font-size:.9rem;margin:0 0 5px; }.service-grid { display:grid;grid-template-columns:repeat(3,1fr);gap:17px; }.service-card { min-height:255px;padding:23px 23px 20px; }.service-top { display:flex;align-items:center;justify-content:space-between; }.service-icon { width:42px;height:42px;border-radius:13px;display:grid;place-items:center;color:#72d8ee;background:rgba(69,179,213,.1);border:1px solid rgba(69,179,213,.15); }.service-number { color:#555965;font-size:.7rem;letter-spacing:.15em; }.service-tag { margin-top:24px;color:#55bfdc;font-size:.65rem;letter-spacing:.12em;text-transform:uppercase; }.service-card h3 { color:#e5e0d5;font:700 1.2rem 'Manrope';margin:7px 0 8px; }.service-card p { min-height:49px;color:#9698a0;font-size:.82rem;line-height:1.6;margin:0; }.card-link { color:#73d3e9;display:flex;align-items:center;gap:8px;border:0;background:none;padding:0;margin-top:17px;cursor:pointer;font-weight:600;font-size:.79rem; }.card-link:hover { color:#b2f0fb; }
.journey-section { background:linear-gradient(100deg,rgba(31,35,43,.72),rgba(20,23,32,.48));border-top:1px solid rgba(95,172,203,.1);border-bottom:1px solid rgba(95,172,203,.1); }.journey { display:grid;grid-template-columns:1fr 1fr;gap:80px;padding-top:81px;padding-bottom:81px;align-items:center; }.journey-copy>p,.trust-card p { max-width:390px;color:#999ba3;line-height:1.75;font-size:.9rem;margin:18px 0 24px; }.steps { border-top:1px solid rgba(90,174,205,.14); }.step { display:grid;grid-template-columns:45px 1fr 20px;gap:14px;align-items:center;border-bottom:1px solid rgba(90,174,205,.14);padding:22px 6px; }.step>span { color:#d0ac51;font:600 .8rem 'Manrope'; }.step h3 { color:#e3ded2;font-size:.94rem;margin:0 0 5px; }.step p { color:#8c8f98;font-size:.77rem;margin:0; }.step>svg { color:#61a780; }
.trust-section { padding-top:100px;padding-bottom:70px; }.trust-card { display:grid;grid-template-columns:65px 1.2fr .8fr;gap:27px;align-items:center;padding:36px;border-radius:20px;border:1px solid rgba(94,183,211,.16);background:radial-gradient(ellipse at 0% 100%,rgba(25,144,188,.08),transparent 52%),linear-gradient(130deg,rgba(27,30,39,.9),rgba(18,21,29,.92)); }.trust-emblem { width:56px;height:56px;display:grid;place-items:center;color:#78d8ef;border:1px solid rgba(100,204,229,.25);border-radius:17px;background:rgba(46,171,211,.08);align-self:start; }.trust-card h2 { font-size:1.85rem;margin-top:13px; }.trust-card p { margin-bottom:0;font-size:.82rem; }.trust-card ul { list-style:none;padding:0;margin:0;display:grid;gap:15px; }.trust-card li { color:#b6b5ae;font-size:.79rem;display:flex;gap:10px;align-items:center; }.trust-card li svg { color:#6bb58d; }
.final-cta { text-align:center;padding-top:58px;padding-bottom:92px;display:flex;align-items:center;flex-direction:column; }.final-cta h2 { margin:14px 0 25px; }.final-cta small { margin-top:15px;color:#737680;font-size:.72rem; }.footer { display:flex;align-items:center;justify-content:space-between;border-top:1px solid rgba(90,174,205,.12);padding:22px 0 27px;color:#777a83;font-size:.69rem; }.footer>a:not(.brand) { color:#a9a396;text-decoration:none; }.footer .brand { transform:scale(.84);transform-origin:left center; }
.chat-fab { position:fixed;z-index:5;bottom:24px;right:25px;display:flex;align-items:center;gap:10px;padding:13px 17px;border-radius:999px;border:1px solid rgba(228,172,63,.4);color:#26180b;background:#e5ad3f;box-shadow:0 12px 40px rgba(0,0,0,.35);cursor:pointer;font-weight:700;font-size:.8rem; }.chat-overlay { position:fixed;z-index:10;inset:0;background:rgba(5,7,11,.54);backdrop-filter:blur(3px);display:flex;justify-content:flex-end;align-items:flex-end;padding:24px; }.chat-panel { width:min(420px,100%);height:min(680px,calc(100vh - 48px));border-radius:22px;overflow:hidden;box-shadow:0 28px 100px #0009;display:flex;flex-direction:column;background:rgba(17,20,29,.97); }.chat-header { display:flex;align-items:center;gap:11px;padding:17px 18px;border-bottom:1px solid rgba(90,174,205,.12); }.chat-avatar { width:36px;height:36px;border-radius:12px;background:rgba(218,158,49,.14);color:#f1c260;display:grid;place-items:center; }.chat-header strong { font-size:.85rem;color:#e8e2d5; }.chat-header small { display:flex;align-items:center;gap:6px;color:#8e929a;font-size:.69rem;margin-top:3px; }.chat-close { margin-left:auto;background:transparent;border:0;color:#aaa;cursor:pointer; }.chat-context { padding:9px 16px;background:rgba(96,157,124,.07);color:#9cb9a7;font-size:.67rem;display:flex;align-items:center;gap:7px; }.chat-messages { flex:1;overflow-y:auto;padding:18px 15px;display:flex;flex-direction:column;gap:12px; }.message-row { display:flex; }.message-row.user { justify-content:flex-end; }.message-bubble { max-width:88%;border:1px solid rgba(83,177,208,.1);border-radius:15px 15px 15px 4px;background:#20232e;color:#d0d0cf;padding:11px 13px;white-space:pre-wrap;font-size:.8rem;line-height:1.6; }.user .message-bubble { border-radius:15px 15px 4px 15px;color:#201b0e;background:#efc56a;border-color:#efc56a; }.quick-prompts { display:grid;gap:7px;margin-top:auto;padding-top:9px; }.quick-prompts button { display:flex;justify-content:space-between;align-items:center;text-align:left;border:1px solid rgba(91,179,209,.17);border-radius:10px;background:rgba(255,255,255,.025);color:#b6d8e5;padding:9px 11px;font-size:.72rem;cursor:pointer; }.quick-prompts button:hover { border-color:#65cbe7; }.chat-input-wrap { border-top:1px solid rgba(90,174,205,.12);padding:13px 14px 10px;display:grid;grid-template-columns:1fr 38px;gap:7px;align-items:end; }.chat-input-wrap textarea { box-sizing:border-box;min-width:0;min-height:42px;max-height:144px;overflow-y:hidden;resize:none;border:1px solid rgba(221,172,76,.22);border-radius:12px;padding:11px 12px;background:#12151e;color:#eee;outline:0;font:inherit;font-size:.8rem;line-height:1.45; }.chat-input-wrap textarea:focus { border-color:rgba(246,193,84,.55); }.chat-input-wrap>button { height:42px;border:0;border-radius:12px;background:#e5ad3f;color:#26180b;display:grid;place-items:center;cursor:pointer; }.chat-input-wrap>button:disabled { opacity:.45;cursor:default; }.chat-input-wrap small { grid-column:1/-1;color:#6f737d;font-size:.61rem;padding:2px 2px 0; }.draft-note { color:#91c7a5;border-top:1px solid #ffffff15;margin-top:8px;padding-top:7px;display:flex;align-items:center;gap:5px;font-size:.7rem; }.typing { display:flex;gap:4px;padding:14px 15px; }.typing i { width:6px;height:6px;border-radius:50%;background:#5bc9e5;animation:pulse 1s infinite; }.typing i:nth-child(2){animation-delay:.15s}.typing i:nth-child(3){animation-delay:.3s}@keyframes pulse{50%{opacity:.3;transform:translateY(-3px)}}
@media(max-width:900px){.desktop-nav{gap:18px;margin-left:0}.region-pill{display:none}.hero-content{width:67%}.stats{gap:25px}.stats div{display:block}.stats span{display:block;margin-top:4px}.trust-card{grid-template-columns:55px 1fr}.trust-card ul{grid-column:2;grid-template-columns:1fr 1fr}.trust-card li:last-child{grid-column:1/-1}}
@media(max-width:680px){.container{width:calc(100% - 32px)}.nav-wrap{height:70px}.desktop-nav,.nav-actions>.ui-button{display:none}.mobile-menu{display:grid;place-items:center;background:none;border:0;color:#ddd;cursor:pointer}.mobile-nav{position:absolute;display:grid;gap:17px;top:64px;right:0;padding:18px;background:#171a23;border:1px solid #393735;border-radius:13px;min-width:180px}.hero{min-height:calc(100svh - 70px);align-items:flex-start}.hero-content{width:calc(100% - 32px);margin-left:16px;padding:86px 0 78px}.hero h1{font-size:3.25rem}.hero-copy{max-width:380px;font-size:.91rem}.hero-caption{right:16px}.hero-trust{margin-top:36px}.stats{gap:12px;padding:17px 0}.stats i{height:35px}.stats div{flex:1}.stats strong{font-size:.78rem}.stats span{font-size:.62rem;line-height:1.4}.section{padding-top:75px;padding-bottom:75px}.section-heading{display:block}.section-heading h2,.journey h2,.final-cta h2{font-size:2.12rem}.section-heading>p{margin-top:15px}.service-grid{grid-template-columns:1fr}.service-card{min-height:225px}.service-card p{min-height:0}.journey{grid-template-columns:1fr;gap:37px;padding-top:63px;padding-bottom:63px}.trust-section{padding-top:68px;padding-bottom:35px}.trust-card{grid-template-columns:1fr;padding:25px;gap:17px}.trust-emblem{width:48px;height:48px}.trust-card h2{font-size:1.65rem}.trust-card ul{grid-column:auto;grid-template-columns:1fr;gap:12px}.trust-card li:last-child{grid-column:auto}.final-cta{padding-top:55px;padding-bottom:75px}.footer{display:grid;grid-template-columns:1fr 1fr;gap:13px}.footer span:nth-child(2){text-align:right}.footer>a:not(.brand){text-align:right}.chat-fab{right:14px;bottom:14px;padding:12px}.chat-fab span{display:none}.chat-overlay{padding:0;align-items:flex-end}.chat-panel{width:100%;height:min(690px,91vh);border-radius:20px 20px 0 0}.hero-ctas{gap:14px;align-items:flex-start;flex-direction:column}}
</style>
