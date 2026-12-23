import { useEffect } from 'react'
import { useQuery } from '@tanstack/react-query'
import { conversationsQueryOptions } from '#/features/conversation/api/queries'
import { toast } from '#/components/ui/toast'
import ConversationsLoading from '#/features/conversation/components/conversations-loading'
import { SidebarMenuButton, SidebarMenuItem } from '#/components/ui/sidebar'
import { Link } from '@tanstack/react-router'

export default function Conversations() {
  const { data, isPending, isError, error } = useQuery(
    conversationsQueryOptions,
  )

  useEffect(() => {
    if (isError) {
      toast.add({
        type: 'error',
        title: 'Failed to fetch conversations',
        description: error.message,
      })
    }
  }, [isError, error])

  if (isPending) return <ConversationsLoading />
  if (!data || data.items.length === 0) return null

  return (
    <span className="group-data-[collapsible=icon]:hidden">
      {data.items.map((conversation) => (
        <SidebarMenuItem key={conversation.id}>
          <SidebarMenuButton
            render={
              <Link
                to="/$conversationId"
                params={{ conversationId: conversation.id }}
                activeProps={{
                  className:
                    'bg-sidebar-accent text-sidebar-accent-foreground font-medium',
                }}
              >
                {conversation.title}
              </Link>
            }
          ></SidebarMenuButton>
        </SidebarMenuItem>
      ))}
    </span>
  )
}
