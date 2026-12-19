import { MessageScrollerProvider } from '#/components/ui/message-scroller'
import Messages from '#/features/messages/components/messages'
import ConversationHeader from '#/features/conversation/components/conversation-header'

import { useChat } from '@ai-sdk/react'
import { DefaultChatTransport } from 'ai'
import type { Message } from '#/features/messages/message.type'
import { useState } from 'react'
import ConversationForm from '#/features/conversation/components/form/conversation-form'
import { useSuspenseQuery } from '@tanstack/react-query'
import { conversationQueryOptions } from '#/features/conversation/api/queries'

interface ConversationProps {
  conversationId: string
}

export default function Conversation({ conversationId }: ConversationProps) {
  const { data: conversation } = useSuspenseQuery(
    conversationQueryOptions(conversationId),
  )
  const { messages, sendMessage, setMessages, status, stop, regenerate } =
    useChat<Message>({
      id: conversationId,
      transport: new DefaultChatTransport({
        api: 'http://localhost:8000/api/v1/chat',
      }),
      onFinish: ({ message, isAbort }) => {
        if (isAbort) markMessageStopped(message.id)
      },
    })

  function markMessageStopped(messageId: string) {
    setMessages((current) =>
      current.map((message) =>
        message.id === messageId
          ? { ...message, metadata: { ...message.metadata, stopped: true } }
          : message,
      ),
    )
  }

  const [userMessage, setUserMessage] = useState('')
  const busy = status === 'submitted' || status === 'streaming'
  const canSend = userMessage.trim().length > 0 && !busy

  function onSubmit() {
    if (!canSend) {
      return
    }
    void sendMessage({ text: userMessage.trim() })
    setUserMessage('')
  }

  return (
    <MessageScrollerProvider>
      <div className="relative flex h-full w-full flex-col gap-4 [[data-slot=preview]:has(&)]:bg-background [[data-slot=preview]:has(&)>div]:p-0!">
        <div className="flex h-full w-full flex-col gap-4">
          <ConversationHeader
            title={conversation.title}
            description={conversation.description}
          />
          <Messages messages={messages} busy={busy} regenerate={regenerate} />
          <div className="px-4 lg:px-[20%] pb-8">
            <ConversationForm
              value={userMessage}
              canSend={canSend}
              busy={busy}
              onStop={stop}
              onChange={setUserMessage}
              onSubmit={onSubmit}
            />
          </div>
        </div>
      </div>
    </MessageScrollerProvider>
  )
}
