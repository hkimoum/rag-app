import { queryOptions } from '@tanstack/react-query'
import { getConversations } from './api'

export const conversationsQueryOptions = queryOptions({
  queryKey: ['conversations'],
  queryFn: getConversations,
})
