import {
  MessageScroller,
  MessageScrollerButton,
  MessageScrollerContent,
  MessageScrollerViewport,
} from '#/components/ui/message-scroller'
import type { Message } from '#/features/messages/message.type'
import AssistantMessage from '#/features/messages/components/assisstant-message'
import UserMessage from '#/features/messages/components/user-message'
import MessagesEmpty from '#/features/messages/components/messages-empty'

interface MessagesProps {
  messages: Array<Message>
  busy: boolean
  regenerate: () => void
}

export default function Messages({
  messages,
  busy,
  regenerate,
}: MessagesProps) {
  const lastMessage = messages.at(-1)
  return (
    <div className="min-h-0 flex-1">
      {messages.length === 0 ? (
        <MessagesEmpty />
      ) : (
        <MessageScroller>
          <MessageScrollerViewport>
            <MessageScrollerContent
              aria-busy={busy}
              className="gap-6 px-4 lg:px-[20%] py-0"
            >
              {messages.map((message) =>
                message.role === 'user' ? (
                  <UserMessage key={message.id} message={message} />
                ) : message.role === 'assistant' ? (
                  <AssistantMessage
                    key={message.id}
                    message={message}
                    isStreaming={busy && message === lastMessage}
                    regenerate={regenerate}
                  />
                ) : null,
              )}
            </MessageScrollerContent>
          </MessageScrollerViewport>
          <MessageScrollerButton />
        </MessageScroller>
      )}
    </div>
  )
}
