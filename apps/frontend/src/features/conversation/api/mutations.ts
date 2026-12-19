import { mutationOptions } from '@tanstack/react-query'
import { createConversation } from '#/features/conversation/api/api'

export const createConversationMutationOptions = mutationOptions({
  mutationFn: createConversation,
})
