export function useAgentChat() {
  const isOpen = useState('agent-chat-open', () => false)
  const requestedPrompt = useState('agent-chat-requested-prompt', () => '')

  function openAgent(prompt = '') {
    requestedPrompt.value = ''
    isOpen.value = true
    if (prompt) queueMicrotask(() => { requestedPrompt.value = prompt })
  }

  function closeAgent() {
    isOpen.value = false
  }

  return { isOpen, requestedPrompt, openAgent, closeAgent }
}
