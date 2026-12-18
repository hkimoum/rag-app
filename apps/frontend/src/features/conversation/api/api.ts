import type { ApiResponse } from '#/types/api-response.type'
import type { PaginatedResponse } from '#/types/paginated-response.type'
import type { Conversation, ConversationResponse } from '../conversation.type'

export async function getConversations(): Promise<
  PaginatedResponse<Conversation>
> {
  const response = await fetch(
    'http://localhost:8000/api/v1/conversations/?page=1&size=10',
  )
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
