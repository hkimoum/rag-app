import type { ApiResponse } from '#/types/api-response.type'
import type { PaginatedResponse } from '#/types/paginated-response.type'
import type {
  Conversation,
  ConversationResponse,
  CreateConversation,
} from '#/features/conversation/conversation.type'

const CONVERSATION_API = import.meta.env.VITE_V1_API_URL + '/conversations/'

export async function getConversations(): Promise<
  PaginatedResponse<Conversation>
> {
  const response = await fetch(`${CONVERSATION_API}?page=1&size=10`)
  if (!response.ok) throw new Error('Failed to fetch conversations')

  const body: ApiResponse<PaginatedResponse<ConversationResponse>> =
    await response.json()

  return {
    ...body.data,
    items: body.data.items.map(
      ({ created_at, updated_at, ...conversation }) => ({
        ...conversation,
        createdAt: created_at,
        updatedAt: updated_at,
      }),
    ),
  }
}

export async function getConversation(
  conversationId: string,
): Promise<Conversation> {
  const response = await fetch(`${CONVERSATION_API}${conversationId}`)
  if (!response.ok)
    throw new Error(`Failed to fetch conversation ${conversationId}`)

  const body: ApiResponse<ConversationResponse> = await response.json()

  const { created_at, updated_at, ...conversation } = body.data

  return {
    ...conversation,
    createdAt: created_at,
    updatedAt: updated_at,
  }
}

export async function createConversation(
  create: CreateConversation,
): Promise<Conversation> {
  const response = await fetch(CONVERSATION_API, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(create),
  })
  if (!response.ok) throw new Error('Failed to create conversation')

  const body: ApiResponse<ConversationResponse> = await response.json()

  const { created_at, updated_at, ...conversation } = body.data

  return {
    ...conversation,
    createdAt: created_at,
    updatedAt: updated_at,
  }
}
