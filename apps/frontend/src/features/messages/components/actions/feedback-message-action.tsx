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

function UpwardSplash() {
  return (
    <ParticlesEffect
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
  )
}

export default function FeedbackMessageAction({
  messageId,
  initialFeedback,
  disabled,
}: FeedbackMessageActionProps) {
  const { conversationId } = useParams({ from: '/$conversationId' })
  const [confirmedFeedback, setConfirmedFeedback] = useState(initialFeedback)
  const [likesClickedHere, setLikesClickedHere] = useState(0)
  const mutation = useMutation({
    ...updateMessageFeedbackMutationOptions,
    onSuccess: (feedback) => setConfirmedFeedback(feedback),
    onError: (error) =>
      toast.add({
        type: 'error',
        title: 'Failed to save feedback',
        description: error.message,
      }),
  })
  const shown = mutation.isPending
    ? mutation.variables.feedback
    : confirmedFeedback

  function toggleLike() {
    if (!mutation.isPending && shown !== 'positive')
      setLikesClickedHere((count) => count + 1)
    toggle('positive')
  }

  function toggle(feedback: Feedback) {
    if (mutation.isPending) return
    mutation.mutate({
      conversationId,
      messageId,
      feedback: shown === feedback ? 'neutral' : feedback,
    })
  }

  return (
    <>
      <Particles animate={likesClickedHere > 0}>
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
        <UpwardSplash key={likesClickedHere} />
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
