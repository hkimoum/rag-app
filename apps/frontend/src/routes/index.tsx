import ConversationInterface from '#/features/conversation/components/conversation-interface'
import { createFileRoute } from '@tanstack/react-router'

export const Route = createFileRoute('/')({ component: Home })

function Home() {
  return (
    <div className="h-dvh w-full">
      <ConversationInterface />
    </div>
  )
}
