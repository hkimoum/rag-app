import type { ApiResponse } from '#/types/api-response.type'
import type { Message, MessageResponse } from '#/features/messages/message.type'
import { toUIMessage } from '#/features/messages/utils'

const MESSAGES_API = import.meta.env.VITE_V1_API_URL + '/conversations/'

export async function getMessages(
  conversationId: string,
): Promise<Array<Message>> {
  const response = await fetch(`${MESSAGES_API}${conversationId}/messages/`)
  if (!response.ok)
    throw new Error(
      `Failed to fetch messages for conversation ${conversationId}`,
    )

  const body: ApiResponse<Array<MessageResponse>> = await response.json()

  return body.data.map(toUIMessage)
}
