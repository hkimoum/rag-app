import { useEffect } from 'react'
import { useQuery } from '@tanstack/react-query'
import { conversationsQueryOptions } from '../api/queries'
import { toast } from '#/components/ui/toast'
import ConversationsLoading from './conversations-loading'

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
    <ul>
      {data.items.map((conversation) => (
        <li key={conversation.id}>
          <h2>{conversation.title}</h2>
          <p>{conversation.description}</p>
        </li>
      ))}
    </ul>
  )
}
