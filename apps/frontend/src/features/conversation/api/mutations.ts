import { mutationOptions } from '@tanstack/react-query'
import { createConversation } from './api'

export const createConversationMutationOptions = mutationOptions({
  mutationFn: createConversation,
})
