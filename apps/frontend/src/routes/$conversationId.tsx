import { conversationQueryOptions } from '#/features/conversation/api/queries'
import Conversation from '#/features/conversation/components/conversation'
import { createFileRoute } from '@tanstack/react-router'

export const Route = createFileRoute('/$conversationId')({
  loader: ({ context: { queryClient }, params: { conversationId } }) => {
    return queryClient.ensureQueryData(conversationQueryOptions(conversationId))
  },
  component: RouteComponent,
})

function RouteComponent() {
  const conversationId = Route.useParams().conversationId
  return <Conversation conversationId={conversationId} />
}
