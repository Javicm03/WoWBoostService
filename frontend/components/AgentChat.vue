<script setup lang="ts">
import { AlertDialogAction, AlertDialogCancel, AlertDialogContent, AlertDialogDescription, AlertDialogOverlay, AlertDialogPortal, AlertDialogRoot, AlertDialogTitle } from 'reka-ui'
import { ArrowRight, Check, Menu, MessageCircle, PanelLeft, ShieldCheck, Trash2, TriangleAlert, X } from 'lucide-vue-next'
import { toast } from 'vue-sonner'

const config = useRuntimeConfig()
const { isOpen: chatOpen, requestedPrompt, openAgent, closeAgent } = useAgentChat()
const {
  initialize,
  sortedConversations,
  activeConversation,
  activeConversationId,
  createNewConversation,
  selectConversation,
  deleteConversation,
  addUserMessage,
  addAssistantMessage,
  setSessionId,
  setEmailConsent,
  setEmailSummarySent,
  setResolved,
  getHistory,
} = useAgentConversations()
const draft = ref('')
const messageInput = ref<HTMLTextAreaElement | null>(null)
const messagesScroll = ref<HTMLElement | null>(null)
const loading = ref(false)
const sidebarOpen = ref(true)
const errorMessage = ref('')
const deleteDialogOpen = ref(false)
const conversationToDelete = ref<{ id: string; title: string } | null>(null)
const quickPrompts = ['Quiero ayuda con una mazmorra', 'Busco coaching para mejorar', 'Tengo un presupuesto concreto']

type MessagePart = { text: string; bold: boolean }

const messages = computed(() => activeConversation.value?.messages ?? [])
const emailConsentPending = computed(() => activeConversation.value?.emailConsent === 'pending')
const conversationResolved = computed(() => activeConversation.value?.resolved === true || activeConversation.value?.emailSummarySent === true)

function splitBold(text: string): MessagePart[] {
  return text.split(/(\*\*[^*\n]+\*\*)/g).filter(Boolean).map((part) => ({
    text: part.replace(/^\*\*|\*\*$/g, ''),
    bold: part.startsWith('**') && part.endsWith('**'),
  }))
}

function resizeMessageInput() {
  const input = messageInput.value
  if (!input) return
  const maxHeight = 144
  input.style.height = 'auto'
  input.style.height = `${Math.min(input.scrollHeight, maxHeight)}px`
  input.style.overflowY = input.scrollHeight > maxHeight ? 'auto' : 'hidden'
}

async function scrollToLatest() {
  await nextTick()
  const container = messagesScroll.value
  if (container) container.scrollTop = container.scrollHeight
}

function newConversation() {
  createNewConversation()
  draft.value = ''
  errorMessage.value = ''
  sidebarOpen.value = true
  nextTick(() => messageInput.value?.focus())
}

function removeConversation(id: string) {
  const conversation = sortedConversations.value.find(({ id: conversationId }) => conversationId === id)
  if (!conversation) return
  conversationToDelete.value = { id: conversation.id, title: conversation.title }
  deleteDialogOpen.value = true
}

function confirmDeleteConversation() {
  const conversation = conversationToDelete.value
  if (!conversation) return
  try {
    if (!deleteConversation(conversation.id)) {
      toast.error('No se pudo borrar la conversación', { description: 'No se encontró en el historial.' })
      conversationToDelete.value = null
      deleteDialogOpen.value = false
      return
    }
    toast.success('Conversación borrada', { description: `«${conversation.title}» se eliminó del historial.` })
    conversationToDelete.value = null
    deleteDialogOpen.value = false
    errorMessage.value = ''
  } catch (error) {
    toast.error('No se pudo borrar la conversación', {
      description: error instanceof Error ? error.message : 'Inténtalo de nuevo.',
    })
  }
}

async function sendMessage(text = draft.value, emailConsent?: 'accepted' | 'declined') {
  const clean = text.trim()
  const conversation = activeConversation.value
  if ((!clean && !emailConsent) || loading.value || !conversation || conversation.resolved || conversation.emailSummarySent) return
  const conversationId = conversation.id
  if (emailConsent) setEmailConsent(conversationId, emailConsent)
  addUserMessage(conversationId, clean || (emailConsent === 'accepted' ? 'Sí, enviar un correo a un booster.' : 'No, no enviar el correo.'))
  const history = getHistory(conversationId).slice(0, -1)
  draft.value = ''
  errorMessage.value = ''
  await nextTick()
  resizeMessageInput()
  await scrollToLatest()
  loading.value = true
  try {
    const result = await $fetch<{ reply: string; draft_created: boolean; email_consent_required: boolean; email_summary_sent: boolean; session_id: string }>(`${config.public.apiBase}/api/chat`, {
      method: 'POST',
      body: { message: clean || 'Confirmación para enviar un correo a un booster.', history, session_id: conversation.sessionId, email_consent: emailConsent },
    })
    if (result.email_summary_sent) {
      toast.success('Correo enviado al equipo', { description: 'El equipo ha recibido el resumen de la conversación.' })
    } else if (emailConsent === 'accepted') {
      toast.error('No se pudo enviar el correo', {
        description: result.reply || 'El asistente no pudo completar el envío.',
      })
    }
    if (activeConversationId.value !== conversationId) return
    setSessionId(conversationId, result.session_id)
    if (result.draft_created && !result.email_summary_sent) setEmailConsent(conversationId, 'pending')
    if (result.email_summary_sent) {
      setEmailSummarySent(conversationId, true)
      setResolved(conversationId, true)
    }
    addAssistantMessage(conversationId, result.reply, result.draft_created)
    await scrollToLatest()
  } catch (error: any) {
    const message = error?.data?.detail || 'No he podido conectar con el asistente. Comprueba que la API de Python esté iniciada.'
    if (emailConsent === 'accepted') {
      toast.error('No se pudo enviar el correo', { description: message })
    }
    if (activeConversationId.value !== conversationId) return
    errorMessage.value = message
    if (emailConsent) setEmailConsent(conversationId, 'pending')
    addAssistantMessage(conversationId, errorMessage.value)
    await scrollToLatest()
  } finally {
    loading.value = false
  }
}

function selectAndFocus(id: string) {
  if (loading.value) return
  selectConversation(id)
  errorMessage.value = ''
  sidebarOpen.value = false
  nextTick(() => messageInput.value?.focus())
}

watch(chatOpen, (isOpen) => {
  if (!isOpen) return
  initialize()
  nextTick(() => {
    sidebarOpen.value = window.innerWidth > 680
    messageInput.value?.focus()
    scrollToLatest()
  })
})

watch(requestedPrompt, async (prompt) => {
  if (!prompt) return
  requestedPrompt.value = ''
  initialize()
  if (activeConversation.value?.resolved || activeConversation.value?.emailSummarySent) {
    createNewConversation()
    draft.value = ''
    errorMessage.value = ''
  }
  if (prompt.startsWith('Hola, me interesa el servicio')) {
    draft.value = prompt
    await nextTick()
    resizeMessageInput()
    messageInput.value?.focus()
  } else {
    await sendMessage(prompt)
  }
})

onMounted(() => initialize())
</script>

<template>
  <Button v-if="!chatOpen" variant="primary" size="sm" class="chat-fab" aria-label="Abrir asistente" @click="openAgent()">
    <MessageCircle :size="20" /><span>¿En qué aventura te ayudamos?</span>
  </Button>

  <div v-if="chatOpen" class="chat-overlay">
    <section id="agent-chat-dialog" class="chat-panel glass" role="dialog" aria-modal="true" aria-labelledby="chat-title">
      <aside id="chat-conversations" class="chat-sidebar" :class="{ 'is-open': sidebarOpen }" aria-label="Conversaciones guardadas">
        <div class="sidebar-heading"><span>HISTORIAL</span><Button variant="ghost" size="icon" class="sidebar-close" aria-label="Ocultar conversaciones" @click="sidebarOpen = false"><X :size="17" /></Button></div>
        <Button variant="outline" class="new-conversation" @click="newConversation"><MessageCircle :size="16" /> Nueva conversación</Button>
        <div v-if="sortedConversations.length" class="conversation-list" role="list" aria-label="Lista de conversaciones">
          <div v-for="conversation in sortedConversations" :key="conversation.id" class="conversation-item" :class="{ active: conversation.id === activeConversationId }" role="listitem">
            <button type="button" class="conversation-select" :aria-current="conversation.id === activeConversationId ? 'page' : undefined" @click="selectAndFocus(conversation.id)"><span class="conversation-title">{{ conversation.title }}</span><small>{{ conversation.messages.length > 1 ? `${conversation.messages.length - 1} mensajes` : 'Sin mensajes' }}</small></button>
            <Button variant="ghost" size="icon" class="conversation-delete" :aria-label="`Borrar ${conversation.title}`" @click="removeConversation(conversation.id)"><Trash2 :size="15" /></Button>
          </div>
        </div>
        <p v-else class="conversation-empty">Crea una conversación para empezar.</p>
      </aside>

      <div class="chat-main">
        <header class="chat-header">
          <Button variant="ghost" size="icon" class="sidebar-toggle" :aria-expanded="sidebarOpen" aria-controls="chat-conversations" :aria-label="sidebarOpen ? 'Ocultar conversaciones' : 'Mostrar conversaciones'" @click="sidebarOpen = !sidebarOpen"><PanelLeft :size="18" /></Button>
          <span class="chat-avatar"><img src="/images/azeroth-boosters-logo.png" alt="Logo de Azeroth Boosters" /></span>
          <div class="chat-heading"><strong id="chat-title">{{ activeConversation?.title || 'Guía de Azeroth' }}</strong><small><span class="online-dot" :class="{ resolved: conversationResolved }" /> {{ conversationResolved ? 'Servicio resuelto' : 'Asistente de aventuras' }}</small></div>
          <Button variant="ghost" size="icon" class="chat-close" @click="closeAgent()" aria-label="Cerrar chat"><X :size="19" /></Button>
        </header>
        <div class="chat-context"><ShieldCheck :size="14" /> Nunca te pediremos la contraseña de tu cuenta.</div>
        <div ref="messagesScroll" class="chat-scroll chat-messages">
          <div v-for="message in messages" :key="message.id" class="message-row" :class="message.role">
            <div class="message-bubble"><template v-for="(part, partIndex) in splitBold(message.content)" :key="partIndex"><strong v-if="part.bold">{{ part.text }}</strong><template v-else>{{ part.text }}</template></template><div v-if="message.draft" class="draft-note"><Check :size="14" /> Borrador guardado para revisión</div></div>
          </div>
          <div v-if="loading" class="message-row assistant"><div class="message-bubble typing" aria-label="El asistente está escribiendo"><i /><i /><i /></div></div>
          <div v-if="messages.length === 1 && !loading && !conversationResolved" class="quick-prompts"><Button v-for="prompt in quickPrompts" :key="prompt" variant="secondary" size="sm" @click="sendMessage(prompt)">{{ prompt }} <ArrowRight :size="13" /></Button></div>
        </div>
        <div v-if="conversationResolved" class="resolved-service" role="status"><Check :size="18" /><div><strong>Servicio resuelto</strong><small>Correo enviado correctamente al equipo. Esta conversación se cerró.</small></div></div>
        <div v-else-if="emailConsentPending && !loading" class="consent-actions" role="group" aria-label="Permiso para enviar un correo"><p>¿Quieres que envíe un correo a un booster para que pueda ponerse en contacto contigo?</p><small>El correo incluirá el método de contacto que nos has indicado. No incluyas contraseñas, tokens, códigos ni datos de pago.</small><div><Button variant="primary" size="sm" @click="sendMessage('', 'accepted')">Sí, enviar correo</Button><Button variant="outline" size="sm" @click="sendMessage('', 'declined')">No, ahora no</Button></div></div>
        <p v-if="errorMessage" class="chat-error" role="alert">{{ errorMessage }}</p>
        <form v-if="!conversationResolved" class="chat-input-wrap" @submit.prevent="sendMessage()">
          <textarea ref="messageInput" v-model="draft" rows="1" placeholder="Escribe tu objetivo…" :disabled="loading" aria-label="Tu mensaje" @input="resizeMessageInput" @keydown.enter.exact.prevent="sendMessage()" />
          <Button type="submit" variant="primary" size="icon" :disabled="!draft.trim() || loading" aria-label="Enviar mensaje"><ArrowRight :size="17" /></Button>
          <small>Enter para enviar · Mayús + Enter para una nueva línea</small>
        </form>
      </div>
    </section>
  </div>

  <AlertDialogRoot v-model:open="deleteDialogOpen">
    <AlertDialogPortal>
      <AlertDialogOverlay class="delete-dialog-overlay" />
      <AlertDialogContent class="delete-dialog-content">
        <div class="delete-dialog-icon"><TriangleAlert :size="20" /></div>
        <AlertDialogTitle class="delete-dialog-title">¿Eliminar conversación?</AlertDialogTitle>
        <AlertDialogDescription class="delete-dialog-description">
          Se eliminará «{{ conversationToDelete?.title }}» de tu historial. Esta acción no se puede deshacer.
        </AlertDialogDescription>
        <div class="delete-dialog-actions">
          <AlertDialogCancel as-child>
            <Button type="button" variant="outline" @click="conversationToDelete = null">Cancelar</Button>
          </AlertDialogCancel>
          <AlertDialogAction as-child>
            <Button type="button" class="delete-dialog-confirm" @click="confirmDeleteConversation"><Trash2 :size="15" /> Eliminar</Button>
          </AlertDialogAction>
        </div>
      </AlertDialogContent>
    </AlertDialogPortal>
  </AlertDialogRoot>
</template>

<style scoped>
.delete-dialog-overlay{position:fixed;z-index:100;inset:0;background:#050805c9;backdrop-filter:blur(5px)}.delete-dialog-content{position:fixed;z-index:101;top:50%;left:50%;width:min(420px,calc(100vw - 32px));transform:translate(-50%,-50%);padding:25px;border:1px solid #bd914b66;border-radius:3px;background:#171e19;box-shadow:0 24px 80px #000b;color:#e8e1d2}.delete-dialog-icon{width:42px;height:42px;display:grid;place-items:center;margin-bottom:16px;border:1px solid #be786166;background:#8c493822;color:#e39a87}.delete-dialog-title{display:block;color:#f0e7d5;font:500 1.65rem/1.1 'Cormorant Garamond',Georgia,serif}.delete-dialog-description{display:block;margin-top:10px;color:#b9b6aa;font-size:.78rem;line-height:1.7}.delete-dialog-actions{display:flex;justify-content:flex-end;gap:9px;margin-top:24px}.delete-dialog-actions :deep(button){min-height:38px;font-size:.7rem}.delete-dialog-confirm{display:inline-flex;align-items:center;justify-content:center;gap:7px;padding:0 14px;border:1px solid #9c5548;background:#8f4038;color:#fff0e8;font-size:.7rem;font-weight:700;cursor:pointer;transition:background .2s}.delete-dialog-confirm:hover{background:#a34b42}
.chat-avatar{width:42px;height:38px;display:grid;place-items:center;overflow:hidden;background:transparent;border:0;flex:none}.chat-avatar img{width:100%;height:100%;object-fit:contain}.chat-overlay{position:fixed;z-index:60;inset:0;background:#050805b8;backdrop-filter:blur(4px);display:flex;justify-content:flex-end;align-items:flex-end;padding:22px}.chat-panel{width:min(850px,100%);height:min(700px,calc(100vh - 44px));border:1px solid #bd914b77;border-radius:3px;overflow:hidden;box-shadow:0 25px 80px #000a;display:flex;background:#151b17}.chat-sidebar{width:245px;flex:none;display:flex;flex-direction:column;gap:13px;padding:17px 12px;background:#101612;border-right:1px solid #bd914b44;overflow:hidden;transition:width .2s ease,padding .2s ease,border-color .2s ease}.chat-sidebar:not(.is-open){width:0;padding-left:0;padding-right:0;border-right-color:transparent}.sidebar-heading{display:flex;align-items:center;justify-content:space-between;padding:0 5px;color:#c9a366;font-size:.59rem;font-weight:700;letter-spacing:.16em}.sidebar-close{display:none}.new-conversation{width:100%;min-height:40px;justify-content:flex-start;color:#d8c9ae!important;border-color:#bd914b66!important;font-size:.7rem!important}.conversation-list{display:grid;gap:4px;overflow-y:auto;padding-right:2px}.conversation-item{display:flex;align-items:stretch;min-width:0;border:1px solid transparent;border-radius:2px}.conversation-item.active{border-color:#bd914b77;background:#24231b}.conversation-select{min-width:0;flex:1;display:grid;gap:4px;padding:10px 8px;border:0;background:transparent;color:#d7d2c6;text-align:left;cursor:pointer}.conversation-select:hover,.conversation-select:focus-visible{background:#ffffff08}.conversation-title{overflow:hidden;color:#e6decb;font-size:.72rem;text-overflow:ellipsis;white-space:nowrap}.conversation-select small{color:#888e83;font-size:.59rem}.conversation-delete{flex:none;align-self:center;margin-right:3px;color:#989486!important}.conversation-delete:hover{color:#e39a87!important;background:#8c493822!important}.conversation-empty{margin:8px 5px;color:#8e968b;font-size:.7rem;line-height:1.6}.chat-main{min-width:0;flex:1;display:flex;flex-direction:column;background:#151b17}.chat-header{display:flex;align-items:center;gap:11px;padding:13px 16px;border-bottom:1px solid #bd914b44}.chat-heading{min-width:0;display:grid;gap:3px}.chat-heading strong{overflow:hidden;color:#eee4d2;font-size:.83rem;text-overflow:ellipsis;white-space:nowrap}.chat-heading small{display:flex;align-items:center;gap:6px;color:#a8a494;font-size:.66rem}.sidebar-toggle{color:#c8b894!important}.chat-close{margin-left:auto;background:transparent;border:0;color:#ccc3b1;cursor:pointer}.chat-context{padding:9px 16px;background:#66816618;color:#bdcbb6;font-size:.66rem;display:flex;align-items:center;gap:7px}.chat-messages{flex:1;overflow-y:auto;padding:20px 20px;display:flex;flex-direction:column;gap:12px;overscroll-behavior:contain}.message-row{display:flex}.message-row.user{justify-content:flex-end}.message-bubble{max-width:88%;border:1px solid #bd914b22;border-radius:2px 12px 12px 12px;background:#252c25;color:#ded8ca;padding:11px 13px;white-space:pre-wrap;font-size:.79rem;line-height:1.6}.message-bubble strong{font-weight:700;color:#f1e5ca}.user .message-bubble{border-radius:12px 2px 12px 12px;color:#211d14;background:#cfa768;border-color:#cfa768}.quick-prompts{display:grid;gap:7px;margin-top:auto;padding-top:9px}.quick-prompts :deep(button){justify-content:space-between;text-align:left;width:100%;height:auto;min-height:38px;padding:9px 11px;border-radius:2px;font-size:.7rem}.chat-error{margin:0;padding:8px 16px;border-top:1px solid #be626277;background:#a92f2f18;color:#f1abab;font-size:.7rem;line-height:1.5}.resolved-service{margin:0 14px 14px;padding:13px 14px;border:1px solid #83a27a66;background:#66816618;color:#cfe0c8;display:flex;align-items:center;gap:10px}.resolved-service strong{display:block;font-size:.76rem}.resolved-service small{display:block;margin-top:3px;color:#abb9a5;font-size:.63rem}.resolved-service svg{color:#91ad87;flex:none}.online-dot.resolved{background:#91ad87}.consent-actions{margin:0 14px 10px;padding:13px 14px;border:1px solid #bd914b66;background:#211f1a}.consent-actions p{margin:0;color:#e8dfce;font-size:.74rem;line-height:1.5}.consent-actions small{display:block;margin-top:6px;color:#aaa99e;font-size:.63rem;line-height:1.5}.consent-actions>div{display:flex;gap:8px;margin-top:11px}.consent-actions :deep(button){min-height:36px;font-size:.68rem}.chat-input-wrap{border-top:1px solid #bd914b44;padding:13px 14px 10px;display:grid;grid-template-columns:1fr 42px;gap:7px;align-items:end}.chat-input-wrap textarea{box-sizing:border-box;min-width:0;min-height:42px;max-height:144px;overflow-y:hidden;resize:none;border:1px solid #bd914b50;border-radius:2px;padding:11px 12px;background:#0f1511;color:#eee;outline:0;font:inherit;font-size:.8rem;line-height:1.45}.chat-input-wrap textarea:focus{border-color:#d0a568}.chat-input-wrap :deep(button){height:42px;width:42px;border-radius:2px}.chat-input-wrap small{grid-column:1/-1;color:#888579;font-size:.61rem;padding:2px 2px 0}.draft-note{color:#adc6a0;border-top:1px solid #ffffff15;margin-top:8px;padding-top:7px;display:flex;align-items:center;gap:5px;font-size:.7rem}.typing{display:flex;gap:4px;padding:14px 15px}.typing i{width:6px;height:6px;background:#bd914b;animation:pulse 1s infinite}@keyframes pulse{50%{opacity:.3;transform:translateY(-3px)}}
@media(max-width:680px){.chat-overlay{padding:0;align-items:flex-end}.chat-panel{width:100%;height:min(720px,94svh);border-radius:3px 3px 0 0}.chat-sidebar{position:absolute;z-index:2;inset:0 auto 0 0;width:min(285px,86%);transform:translateX(-105%);transition:transform .2s ease;box-shadow:18px 0 40px #0008}.chat-sidebar.is-open{transform:translateX(0)}.chat-sidebar:not(.is-open){width:min(285px,86%);padding-left:12px;padding-right:12px;border-right-color:#bd914b44}.sidebar-close{display:grid}.chat-main{width:100%}.chat-messages{padding:17px 14px}.message-bubble{max-width:92%}}
@media(prefers-reduced-motion:reduce){.chat-sidebar{transition:none}.typing i{animation:none}}
</style>
