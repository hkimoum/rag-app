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
import { formatMessageTime } from '#/features/messages/utils'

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
          {/* wrapper shrink-wraps the bubble so the footer spans exactly the bubble width */}
          <div className="flex w-fit max-w-[80%] flex-col gap-2.5 self-end">
            <Bubble align="end" variant="question" className="max-w-full">
              <BubbleContent>{getMessageText(message)}</BubbleContent>
            </Bubble>
            <MessageFooter className="w-full gap-3 px-0 group-data-[align=end]/message:justify-between">
              <section className="flex items-center">
                <CopyMessageAction message={getMessageText(message)} />
                <MessageAction label="Edit">
                  <PencilIcon />
                </MessageAction>
              </section>
              <time
                className="leading-none"
                dateTime={message.metadata?.createdAt}
              >
                {message.metadata?.createdAt &&
                  formatMessageTime(message.metadata.createdAt)}
              </time>
            </MessageFooter>
          </div>
        </MessageContent>
      </Message>
    </MotionMessageScrollerItem>
  )
}
