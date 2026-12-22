import { queryOptions } from '@tanstack/react-query'
import { getMessages } from '#/features/messages/api/api'

export const messagesQueryOptions = (conversationId: string) =>
  queryOptions({
    queryKey: ['messages', { conversationId }],
    queryFn: () => getMessages(conversationId),
  })
