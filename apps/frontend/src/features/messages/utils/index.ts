import type {
  IsoDateTime,
  Message,
  MessageResponse,
} from '#/features/messages/message.type'

export function toUIMessage(message: MessageResponse): Message {
  if (!isUIMessageRole(message.role))
    throw new Error(`Unsupported message role "${message.role}"`)

  return {
    id: message.id,
    role: message.role,
    parts: message.parts,
    metadata: {
      model: message.metadata?.model ?? undefined,
      usage: message.metadata?.usage ?? undefined,
      createdAt: message.created_at,
      feedback: message.feedback,
    },
  }
}

// Today: "14:05". Same year: "Dec 22, 14:05". Older: "Dec 22, 2025, 14:05".
export function formatMessageTime(isoDate: IsoDateTime): string {
  const date = new Date(isoDate)
  const now = new Date()
  const time = { hour: '2-digit', minute: '2-digit' } as const
  if (date.toDateString() === now.toDateString())
    return date.toLocaleTimeString([], time)

  const day = {
    month: 'short',
    day: 'numeric',
    year: date.getFullYear() === now.getFullYear() ? undefined : 'numeric',
  } as const
  return date.toLocaleString([], { ...day, ...time })
}

function isUIMessageRole(role: string): role is Message['role'] {
  return (
    role === 'system' ||
    role === 'developer' ||
    role === 'user' ||
    role === 'assistant'
  )
}
