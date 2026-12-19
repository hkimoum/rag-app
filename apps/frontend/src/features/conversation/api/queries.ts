import { queryOptions } from '@tanstack/react-query'
import {
  getConversation,
  getConversations,
} from '#/features/conversation/api/api'

export const conversationsQueryOptions = queryOptions({
  queryKey: ['conversations'],
  queryFn: getConversations,
})

export const conversationQueryOptions = (conversationId: string) =>
  queryOptions({
    queryKey: ['conversations', { conversationId }],
    queryFn: () => getConversation(conversationId),
  })
