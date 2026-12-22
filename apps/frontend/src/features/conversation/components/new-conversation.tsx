import ConversationHeader from '#/features/conversation/components/conversation-header'
import NewConversationForm from '#/features/conversation/components/form/new-conversation-form'
import { useState } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { createConversationMutationOptions } from '#/features/conversation/api/mutations'
import MessagesEmpty from '#/features/messages/components/messages-empty'
import { useNavigate } from '@tanstack/react-router'

export default function NewConversation() {
  const navigate = useNavigate()
  const { mutate, isPending } = useMutation(createConversationMutationOptions)
  const [userMessage, setUserMessage] = useState('')
  const canSend = userMessage.trim().length > 0 && !isPending
  const queryClient = useQueryClient()

  function onSubmit() {
    if (!canSend) {
      return
    }
    const message = userMessage.trim()
    mutate(
      {
        title: message.split(/\s+/).slice(0, 5).join(' '),
        description: 'Placeholder Description',
      },
      {
        onSuccess: (conversation) => {
          setUserMessage('')
          queryClient.invalidateQueries({
            queryKey: ['conversations'],
          })
          void navigate({
            to: '/$conversationId',
            params: { conversationId: conversation.id },
            search: { message },
          })
        },
      },
    )
  }

  return (
    <div className="relative flex h-full w-full flex-col gap-4 [[data-slot=preview]:has(&)]:bg-background [[data-slot=preview]:has(&)>div]:p-0!">
      <div className="flex h-full w-full flex-col gap-4">
        <ConversationHeader />
        <div className="min-h-0 flex-1">
          <MessagesEmpty />
        </div>
        <div className="px-4 lg:px-[20%] pb-8">
          <NewConversationForm
            value={userMessage}
            canSend={canSend}
            onChange={setUserMessage}
            onSubmit={onSubmit}
          />
        </div>
      </div>
    </div>
  )
}
