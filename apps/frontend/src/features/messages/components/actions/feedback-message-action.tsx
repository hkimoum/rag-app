import { ThumbsDownIcon, ThumbsUpIcon } from 'lucide-react'
import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import { useParams } from '@tanstack/react-router'
import { toast } from '#/components/ui/toast'
import MessageAction from '#/features/messages/components/actions/message-action'
import { updateMessageFeedbackMutationOptions } from '#/features/messages/api/mutations'
import type { Feedback } from '#/features/messages/message.type'

interface FeedbackMessageActionProps {
  messageId: string
  initialFeedback: Feedback
  disabled: boolean
}

export default function FeedbackMessageAction({
  messageId,
  initialFeedback,
  disabled,
}: FeedbackMessageActionProps) {
  const { conversationId } = useParams({ from: '/$conversationId' })
  // Last value the server confirmed; while a request is in flight we show its value instead.
  const [saved, setSaved] = useState(initialFeedback)
  const mutation = useMutation({
    ...updateMessageFeedbackMutationOptions,
    onSuccess: (feedback) => setSaved(feedback),
    onError: (error) =>
      toast.add({
        type: 'error',
        title: 'Failed to save feedback',
        description: error.message,
      }),
  })
  const shown = mutation.isPending ? mutation.variables.feedback : saved

  function toggle(feedback: Feedback) {
    mutation.mutate({
      conversationId,
      messageId,
      feedback: shown === feedback ? 'neutral' : feedback,
    })
  }

  return (
    <>
      <MessageAction
        label="Good response"
        aria-pressed={shown === 'positive'}
        disabled={disabled || mutation.isPending}
        onClick={() => toggle('positive')}
      >
        <ThumbsUpIcon
          className={shown === 'positive' ? 'fill-current' : undefined}
        />
      </MessageAction>
      <MessageAction
        label="Bad response"
        aria-pressed={shown === 'negative'}
        disabled={disabled || mutation.isPending}
        onClick={() => toggle('negative')}
      >
        <ThumbsDownIcon
          className={shown === 'negative' ? 'fill-current' : undefined}
        />
      </MessageAction>
    </>
  )
}
