import { mutationOptions } from '@tanstack/react-query'
import { updateMessageFeedback } from '#/features/messages/api/api'

export const updateMessageFeedbackMutationOptions = mutationOptions({
  mutationFn: updateMessageFeedback,
})
