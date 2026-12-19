import { Bubble, BubbleContent } from '@/components/ui/bubble'
import { Message, MessageContent, MessageFooter } from '@/components/ui/message'
import { MessageScrollerItem } from '@/components/ui/message-scroller'
import { getMessageText } from '@/lib/ai'
import { MESSAGE_ANIMATIONS } from '@/lib/message-animation'
import { PencilIcon } from 'lucide-react'
import { motion, useReducedMotion } from 'motion/react'
import type { Message as MessageType } from '#/features/messages/message.type'
import CopyMessageAction from '#/features/messages/components/actions/copy-message-action'
import MessageAction from '#/features/messages/components/actions/message-action'

const MotionMessageScrollerItem = motion.create(MessageScrollerItem)

export default function UserMessage({ message }: { message: MessageType }) {
  const shouldReduceMotion = useReducedMotion()

  return (
    <MotionMessageScrollerItem
      messageId={message.id}
      scrollAnchor
      variants={MESSAGE_ANIMATIONS['slide-up'].variants}
      initial={shouldReduceMotion ? false : 'initial'}
      animate="animate"
    >
      <Message align="end">
        <MessageContent>
          <Bubble align="end" variant="muted">
            <BubbleContent>{getMessageText(message)}</BubbleContent>
          </Bubble>
          <MessageFooter className="px-0">
            <CopyMessageAction message={getMessageText(message)} />
            <MessageAction label="Edit">
              <PencilIcon />
            </MessageAction>
          </MessageFooter>
        </MessageContent>
      </Message>
    </MotionMessageScrollerItem>
  )
}
