import ConversationHeader from '#/features/conversation/components/conversation-header'
import ConversationForm from '#/features/conversation/components/form/conversation-form'
import { useState } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { createConversationMutationOptions } from '#/features/conversation/api/mutations'
import { FilesIcon } from 'lucide-react'
import { Link, useNavigate } from '@tanstack/react-router'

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
    <div className="flex h-full w-full flex-col overflow-y-auto">
      <ConversationHeader title="New conversation" className="md:hidden" />
      <div className="page-column my-auto flex flex-col gap-4 pt-6 pb-24">
        <h2 className="text-3xl font-semibold tracking-tight text-balance">
          What do you want to find?
        </h2>
        <ConversationForm
          value={userMessage}
          canSend={canSend}
          autoFocus
          onChange={setUserMessage}
          onSubmit={onSubmit}
        />
        <p className="flex flex-wrap items-center gap-x-2 gap-y-1 text-sm text-muted-foreground">
          <FilesIcon className="size-4" aria-hidden="true" />
          Searches your uploaded documents
          <Link
            to="/documents"
            className="font-medium text-primary underline underline-offset-4"
          >
            Manage documents
          </Link>
        </p>
      </div>
    </div>
  )
}
