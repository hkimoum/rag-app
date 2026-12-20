import { MessageScrollerProvider } from '#/components/ui/message-scroller'
import ConversationHeader from '#/features/conversation/components/conversation-header'

import { useChat } from '@ai-sdk/react'
import { DefaultChatTransport } from 'ai'
import type { Message } from '#/features/messages/message.type'
import { useState } from 'react'
import ConversationForm from '#/features/conversation/components/form/conversation-form'
import { useMutation } from '@tanstack/react-query'
import { createConversationMutationOptions } from '#/features/conversation/api/mutations'
import MessagesEmpty from '#/features/messages/components/messages-empty'
import { useNavigate } from '@tanstack/react-router'

export default function NewConversation() {
  const { setMessages, status, stop } = useChat<Message>({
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

  const navigate = useNavigate()
  const { mutate, isPending } = useMutation(createConversationMutationOptions)
  const [userMessage, setUserMessage] = useState('')
  const busy = status === 'submitted' || status === 'streaming'
  const canSend = userMessage.trim().length > 0 && !busy && !isPending

  function onSubmit() {
    if (!canSend) {
      return
    }
    mutate(
      {
        title: userMessage.split(' ')[0],
        description: 'Placeholder Description',
      },
      {
        onSuccess: (conversation) => {
          void navigate({
            to: '/$conversationId',
            params: { conversationId: conversation.id },
          })
        },
      },
    )
    setUserMessage('')
  }

  return (
    <MessageScrollerProvider>
      <div className="relative flex h-full w-full flex-col gap-4 [[data-slot=preview]:has(&)]:bg-background [[data-slot=preview]:has(&)>div]:p-0!">
        <div className="flex h-full w-full flex-col gap-4">
          <ConversationHeader />
          <div className="min-h-0 flex-1">
            <MessagesEmpty />
          </div>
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
