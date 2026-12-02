export type ChatMessage = {
  id: string
  role: 'assistant' | 'user'
  content: string
  draft?: boolean
}

export type Conversation = {
  id: string
  sessionId?: string
  title: string
  messages: ChatMessage[]
  emailConsent?: 'pending' | 'accepted' | 'declined' | null
  emailSummarySent?: boolean
  resolved?: boolean
  createdAt: number
  updatedAt: number
}

const STORAGE_KEY = 'azeroth-boosters-chat-v1'
const WELCOME_MESSAGE = '¡Bienvenido, aventurero! Cuéntame qué objetivo tienes en WoW Forever y te ayudaré a encontrar el tipo de apoyo adecuado. ¿Qué te gustaría conseguir?'

function createId() {
  if (import.meta.client && typeof crypto !== 'undefined' && crypto.randomUUID) return crypto.randomUUID()
  return `${Date.now()}-${Math.random().toString(36).slice(2)}`
}

function createConversation(): Conversation {
  const now = Date.now()
  return {
    id: createId(),
    title: 'Nueva conversación',
    messages: [{ id: createId(), role: 'assistant', content: WELCOME_MESSAGE }],
    createdAt: now,
    updatedAt: now,
  }
}

export function useAgentConversations() {
  const conversations = useState<Conversation[]>('agent-conversations', () => [])
  const activeConversationId = useState<string | null>('agent-active-conversation', () => null)
  const initialized = useState('agent-conversations-initialized', () => false)

  const activeConversation = computed(() => conversations.value.find(({ id }) => id === activeConversationId.value) ?? conversations.value[0] ?? null)
  const sortedConversations = computed(() => [...conversations.value].sort((a, b) => b.updatedAt - a.updatedAt))

  function persist() {
    if (!import.meta.client || !initialized.value) return
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify({ conversations: conversations.value, activeConversationId: activeConversationId.value }))
    } catch {
      // Local storage is optional; the in-memory chat remains available.
    }
  }

  function initialize() {
    if (!import.meta.client || initialized.value) return
    initialized.value = true
    try {
      const saved = localStorage.getItem(STORAGE_KEY)
      if (saved) {
        const parsed = JSON.parse(saved)
        if (Array.isArray(parsed.conversations) && parsed.conversations.length) conversations.value = parsed.conversations
        if (typeof parsed.activeConversationId === 'string') activeConversationId.value = parsed.activeConversationId
      }
    } catch {
      conversations.value = []
      activeConversationId.value = null
    }
    if (!conversations.value.length) {
      const conversation = createConversation()
      conversations.value = [conversation]
      activeConversationId.value = conversation.id
    } else if (!activeConversation.value) {
      activeConversationId.value = conversations.value[0].id
    }
    persist()
  }

  function createNewConversation() {
    const conversation = createConversation()
    conversations.value = [conversation, ...conversations.value]
    activeConversationId.value = conversation.id
    persist()
    return conversation
  }

  function selectConversation(id: string) {
    if (!conversations.value.some((conversation) => conversation.id === id)) return
    activeConversationId.value = id
    persist()
  }

  function deleteConversation(id: string) {
    const index = conversations.value.findIndex((conversation) => conversation.id === id)
    if (index === -1) return false
    conversations.value.splice(index, 1)
    if (activeConversationId.value === id) {
      activeConversationId.value = conversations.value[0]?.id ?? null
    }
    if (!conversations.value.length) createNewConversation()
    persist()
    return true
  }

  function addUserMessage(conversationId: string, content: string) {
    const conversation = conversations.value.find(({ id }) => id === conversationId)
    if (!conversation) return
    conversation.messages.push({ id: createId(), role: 'user', content })
    if (conversation.title === 'Nueva conversación') conversation.title = content.replace(/\s+/g, ' ').trim().slice(0, 42) || 'Nueva conversación'
    conversation.updatedAt = Date.now()
    persist()
  }

  function addAssistantMessage(conversationId: string, content: string, draft = false) {
    const conversation = conversations.value.find(({ id }) => id === conversationId)
    if (!conversation) return
    conversation.messages.push({ id: createId(), role: 'assistant', content, draft })
    conversation.updatedAt = Date.now()
    persist()
  }

  function setSessionId(conversationId: string, sessionId: string) {
    const conversation = conversations.value.find(({ id }) => id === conversationId)
    if (!conversation) return
    conversation.sessionId = sessionId
    conversation.updatedAt = Date.now()
    persist()
  }

  function setEmailConsent(conversationId: string, consent: 'pending' | 'accepted' | 'declined') {
    const conversation = conversations.value.find(({ id }) => id === conversationId)
    if (!conversation) return
    conversation.emailConsent = consent
    conversation.updatedAt = Date.now()
    persist()
  }

  function setEmailSummarySent(conversationId: string, sent: boolean) {
    const conversation = conversations.value.find(({ id }) => id === conversationId)
    if (!conversation) return
    conversation.emailSummarySent = sent
    conversation.emailConsent = sent ? 'accepted' : conversation.emailConsent
    if (sent) conversation.resolved = true
    conversation.updatedAt = Date.now()
    persist()
  }

  function setResolved(conversationId: string, resolved: boolean) {
    const conversation = conversations.value.find(({ id }) => id === conversationId)
    if (!conversation) return
    conversation.resolved = resolved
    conversation.updatedAt = Date.now()
    persist()
  }

  function getHistory(conversationId: string) {
    const conversation = conversations.value.find(({ id }) => id === conversationId)
    return (conversation?.messages ?? []).slice(-20).map(({ role, content }) => ({ role, content }))
  }

  return {
    conversations,
    sortedConversations,
    activeConversation,
    activeConversationId,
    initialize,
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
  }
}
