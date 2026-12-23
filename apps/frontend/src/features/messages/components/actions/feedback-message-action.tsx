import {
  Particles,
  ParticlesEffect,
} from '@animate-ui/react/primitives/effects/particles'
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
  // Counts likes clicked here, so messages already liked on load don't splash.
  const [splashCount, setSplashCount] = useState(0)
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

  function toggleLike() {
    if (!mutation.isPending && shown !== 'positive')
      setSplashCount((count) => count + 1)
    toggle('positive')
  }

  function toggle(feedback: Feedback) {
    // Ignore clicks while saving. Disabling the button instead would reopen its tooltip over the splash.
    if (mutation.isPending) return
    mutation.mutate({
      conversationId,
      messageId,
      feedback: shown === feedback ? 'neutral' : feedback,
    })
  }

  return (
    <>
      <Particles animate={splashCount > 0}>
        <MessageAction
          label="Good response"
          aria-pressed={shown === 'positive'}
          disabled={disabled}
          onClick={toggleLike}
        >
          <ThumbsUpIcon
            className={shown === 'positive' ? 'fill-primary' : undefined}
          />
        </MessageAction>
        {/* Fans upward: the message row clips anything painted below it. */}
        <ParticlesEffect
          key={splashCount}
          className="pointer-events-none size-1.5 rounded-full bg-primary"
          side="top"
          sideOffset={-10}
          alignOffset={-3}
          count={9}
          radius={32}
          spread={-180}
          duration={0.6}
          holdDelay={0}
        />
      </Particles>
      <MessageAction
        label="Bad response"
        aria-pressed={shown === 'negative'}
        disabled={disabled}
        onClick={() => toggle('negative')}
      >
        <ThumbsDownIcon
          className={shown === 'negative' ? 'fill-current' : undefined}
        />
      </MessageAction>
    </>
  )
}
