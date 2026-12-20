import type { Message, MessageResponse } from '#/features/messages/message.type'

export function toUIMessage(message: MessageResponse): Message {
  if (!isUIMessageRole(message.role))
    throw new Error(`Unsupported message role "${message.role}"`)

  return {
    id: message.id,
    role: message.role,
    parts: [{ type: 'text', text: message.content }],
  }
}

function isUIMessageRole(role: string): role is Message['role'] {
  return (
    role === 'system' ||
    role === 'developer' ||
    role === 'user' ||
    role === 'assistant'
  )
}
