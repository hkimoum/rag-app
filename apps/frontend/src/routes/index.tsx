import NewConversation from '#/features/conversation/components/new-conversation'
import { createFileRoute } from '@tanstack/react-router'

export const Route = createFileRoute('/')({ component: Home })

function Home() {
  return (
    <div className="h-dvh w-full">
      <NewConversation />
    </div>
  )
}
