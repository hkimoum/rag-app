import { ThumbsDownIcon, ThumbsUpIcon } from 'lucide-react'
import { useState } from 'react'
import MessageAction from '#/features/messages/components/actions/message-action'

export default function FeedbackMessageAction() {
  const [feedback, setFeedback] = useState<'like' | 'dislike' | null>(null)
  return (
    <>
      <MessageAction
        label="Good response"
        aria-pressed={feedback === 'like'}
        onClick={() => setFeedback(feedback === 'like' ? null : 'like')}
      >
        <ThumbsUpIcon
          className={feedback === 'like' ? 'fill-current' : undefined}
        />
      </MessageAction>
      <MessageAction
        label="Bad response"
        aria-pressed={feedback === 'dislike'}
        onClick={() => setFeedback(feedback === 'dislike' ? null : 'dislike')}
      >
        <ThumbsDownIcon
          className={feedback === 'dislike' ? 'fill-current' : undefined}
        />
      </MessageAction>
    </>
  )
}
