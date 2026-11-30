<script setup lang="ts">
import { DialogClose, DialogContent, DialogDescription, DialogOverlay, DialogPortal, DialogRoot, DialogTitle, DialogTrigger } from 'reka-ui'
import { ArrowRight, BookOpen, Compass, House, LockKeyhole, Menu, MessageCircle, ShieldCheck, UsersRound, X } from 'lucide-vue-next'

const route = useRoute()
const { openAgent } = useAgentChat()
const sidebarOpen = ref(false)

const pageLinks = [
  { label: 'Inicio', description: 'La entrada a Azeroth', href: '/#inicio', icon: House },
  { label: 'Servicios', description: 'Explora el catálogo', href: '/servicios', icon: BookOpen },
  { label: 'Boosters', description: 'Conoce al equipo', href: '/boosters', icon: UsersRound },
  { label: 'Privacidad', description: 'Datos y confianza', href: '/privacidad', icon: LockKeyhole },
]

const homeLinks = [
  { label: 'Cómo funciona', href: '/#como-funciona', icon: Compass },
  { label: 'Seguridad', href: '/#seguridad', icon: ShieldCheck },
]

function isActive(href: string) {
  if (href === '/#inicio') {
    return route.path === '/' && (!route.hash || route.hash === '#inicio')
  }
  return route.fullPath === href
}

function startConversation() {
  sidebarOpen.value = false
  openAgent()
}
</script>

<template>
  <DialogRoot v-model:open="sidebarOpen">
    <DialogTrigger as-child>
      <button class="sidebar-trigger" type="button" aria-label="Abrir navegación del sitio">
        <Menu :size="17" />
        <span>Explorar</span>
      </button>
    </DialogTrigger>

    <DialogPortal>
      <DialogOverlay class="sidebar-overlay" />
      <DialogContent class="sidebar-panel" @keydown.esc.prevent.stop="sidebarOpen = false">
        <div class="sidebar-header">
          <div class="sidebar-brand">
            <img src="/images/azeroth-boosters-logo.png" alt="" />
            <div>
              <DialogTitle class="sidebar-title">Azeroth Boosters</DialogTitle>
              <p>CRÓNICAS DEL GREMIO</p>
            </div>
          </div>
          <DialogClose as-child>
            <button class="sidebar-close" type="button" aria-label="Cerrar navegación">
              <X :size="18" />
            </button>
          </DialogClose>
        </div>
        <DialogDescription class="sr-only">Accesos a las páginas y secciones de Azeroth Boosters.</DialogDescription>

        <nav class="sidebar-navigation" aria-label="Navegación del sitio">
          <section class="sidebar-group">
            <h2>EL GREMIO</h2>
            <NuxtLink
              v-for="item in pageLinks"
              :key="item.href"
              :to="item.href"
              class="sidebar-link"
              :class="{ 'is-active': isActive(item.href) }"
              :aria-current="isActive(item.href) ? 'page' : undefined"
              @click="sidebarOpen = false"
            >
              <component :is="item.icon" :size="17" />
              <span>{{ item.label }}<small>{{ item.description }}</small></span>
              <ArrowRight :size="14" class="sidebar-link-arrow" />
            </NuxtLink>
          </section>

          <section class="sidebar-group">
            <h2>EN LA PORTADA</h2>
            <NuxtLink
              v-for="item in homeLinks"
              :key="item.href"
              :to="item.href"
              class="sidebar-link sidebar-link-compact"
              :class="{ 'is-active': isActive(item.href) }"
              :aria-current="isActive(item.href) ? 'page' : undefined"
              @click="sidebarOpen = false"
            >
              <component :is="item.icon" :size="17" />
              <span>{{ item.label }}</span>
              <ArrowRight :size="14" class="sidebar-link-arrow" />
            </NuxtLink>
          </section>
        </nav>

        <div class="sidebar-footer">
          <div class="sidebar-note">
            <span class="sidebar-online-dot" />
            <span>EU · AZEROTH FOREVER</span>
          </div>
          <button class="sidebar-chat-button" type="button" @click="startConversation">
            <MessageCircle :size="16" />
            <span>Hablar con el asistente</span>
            <ArrowRight :size="15" />
          </button>
        </div>
      </DialogContent>
    </DialogPortal>
  </DialogRoot>
</template>

<style scoped>
.sidebar-trigger{position:fixed;z-index:24;top:16px;left:16px;display:inline-flex;height:40px;align-items:center;gap:9px;padding:0 13px;border:1px solid #bd914b88;border-radius:2px;color:#e8e1d2;background:#141a15;box-shadow:0 10px 28px #0008;font-size:.7rem;font-weight:600;letter-spacing:.07em;cursor:pointer;transition:background .2s,border-color .2s,transform .2s}
.sidebar-trigger svg{color:#d2ab6b}
.sidebar-trigger:hover{transform:translateY(-2px);border-color:#d2ab6b;background:#1b231c}
.sidebar-overlay{position:fixed;z-index:90;inset:0;background:#050805c9;backdrop-filter:blur(5px)}
.sidebar-panel{position:fixed;z-index:91;inset:0 auto 0 0;display:flex;width:min(330px,calc(100vw - 30px));flex-direction:column;padding:23px 18px 18px;border:0;border-right:1px solid #bd914b66;outline:none;background:#101613;box-shadow:24px 0 70px #0009;color:#e8e1d2}
.sidebar-header{display:flex;align-items:center;justify-content:space-between;padding:1px 3px 22px;border-bottom:1px solid #bd914b44}
.sidebar-brand{display:flex;min-width:0;align-items:center;gap:11px}
.sidebar-brand img{width:53px;height:49px;object-fit:contain;filter:drop-shadow(0 3px 8px #0008)}
.sidebar-brand>div{display:grid;gap:5px}
.sidebar-title{color:#eee6d6;font:600 .76rem 'DM Sans',sans-serif;letter-spacing:.12em;text-transform:uppercase}
.sidebar-brand p{margin:0;color:#9c906f;font-size:.53rem;font-weight:700;letter-spacing:.18em}
.sidebar-close{display:grid;width:36px;height:36px;place-items:center;border:1px solid #bd914b44;border-radius:2px;color:#c9c0ad;background:transparent;cursor:pointer;transition:color .2s,border-color .2s,background .2s}
.sidebar-close:hover{border-color:#bd914b;background:#bd914b18;color:#f0d7a4}
.sidebar-navigation{display:grid;gap:27px;overflow-y:auto;padding:25px 0;scrollbar-color:#526b5d transparent;scrollbar-width:thin}
.sidebar-group{display:grid;gap:5px}
.sidebar-group h2{margin:0 0 7px;padding:0 9px;color:#a8946c;font-size:.56rem;font-weight:700;letter-spacing:.2em}
.sidebar-link{display:grid;min-height:57px;grid-template-columns:20px minmax(0,1fr) 16px;align-items:center;gap:11px;padding:8px 10px;border:1px solid transparent;border-radius:2px;color:#c6c0b1;text-decoration:none;transition:color .18s,border-color .18s,background .18s}
.sidebar-link>svg:first-child{color:#9e967f;transition:color .18s}
.sidebar-link>span{display:grid;gap:4px;font-size:.77rem;font-weight:600}
.sidebar-link small{color:#8f9388;font-size:.61rem;font-weight:400;letter-spacing:.01em}
.sidebar-link-arrow{color:#766f5f;opacity:0;transform:translateX(-4px);transition:opacity .18s,transform .18s}
.sidebar-link:hover,.sidebar-link:focus-visible{border-color:#bd914b55;background:#ffffff06;color:#e8d2a7}
.sidebar-link:hover>svg:first-child,.sidebar-link.is-active>svg:first-child{color:#d2ab6b}
.sidebar-link:hover .sidebar-link-arrow,.sidebar-link.is-active .sidebar-link-arrow{opacity:1;transform:translateX(0)}
.sidebar-link.is-active{border-color:#bd914b77;background:linear-gradient(90deg,#bd914b1c,transparent);color:#e8d2a7}
.sidebar-link-compact{min-height:43px}
.sidebar-link-compact>span{font-size:.72rem}
.sidebar-footer{display:grid;gap:15px;margin-top:auto;padding-top:16px;border-top:1px solid #bd914b44}
.sidebar-note{display:flex;align-items:center;gap:8px;padding:0 4px;color:#999487;font-size:.56rem;font-weight:600;letter-spacing:.13em}
.sidebar-online-dot{width:7px;height:7px;border-radius:50%;background:#83a27a;box-shadow:0 0 9px #83a27a88}
.sidebar-chat-button{display:grid;min-height:44px;grid-template-columns:18px minmax(0,1fr) 16px;align-items:center;gap:10px;padding:0 12px;border:1px solid #bd914b;background:#bd914b;color:#171810;text-align:left;font-size:.7rem;font-weight:700;cursor:pointer;transition:background .2s}
.sidebar-chat-button:hover{background:#d2ab6b}
.sidebar-chat-button>svg:last-child{justify-self:end}
.sidebar-panel[data-state='open']{animation:sidebar-in .22s cubic-bezier(.2,.7,.2,1) both}
.sidebar-panel[data-state='closed']{animation:sidebar-out .16s ease both}
.sidebar-overlay[data-state='open']{animation:overlay-in .2s ease both}
.sidebar-overlay[data-state='closed']{animation:overlay-out .16s ease both}
@keyframes sidebar-in{from{transform:translateX(-18px);opacity:.7}to{transform:translateX(0);opacity:1}}
@keyframes sidebar-out{to{transform:translateX(-14px);opacity:0}}
@keyframes overlay-in{from{opacity:0}to{opacity:1}}
@keyframes overlay-out{to{opacity:0}}
@media(max-width:680px){
  .sidebar-trigger{top:16px;left:14px}
}
@media(prefers-reduced-motion:reduce){
  .sidebar-trigger,.sidebar-link,.sidebar-link-arrow,.sidebar-panel[data-state],.sidebar-overlay[data-state]{transition:none;animation:none}
}
</style>
