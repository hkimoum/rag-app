import { conversationQueryOptions } from '#/features/conversation/api/queries'
import Conversation from '#/features/conversation/components/conversation'
import { messagesQueryOptions } from '#/features/messages/api/queries'
import { createFileRoute } from '@tanstack/react-router'

export const Route = createFileRoute('/$conversationId')({
  validateSearch: (search: Record<string, unknown>) => ({
    message: typeof search.message === 'string' ? search.message : undefined,
  }),
  loader: async ({ context: { queryClient }, params: { conversationId } }) => {
    await Promise.all([
      queryClient.ensureQueryData(conversationQueryOptions(conversationId)),
      queryClient.ensureQueryData(messagesQueryOptions(conversationId)),
    ])
  },
  component: RouteComponent,
})

function RouteComponent() {
  const conversationId = Route.useParams().conversationId
  const { message } = Route.useSearch()
  return (
    <Conversation
      conversationId={conversationId}
      initialUserMessage={message}
    />
  )
}
