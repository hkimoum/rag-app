export type Conversation = {
  id: string
  title: string
  description: string
  createdAt: string
  updatedAt: string
}

export type ConversationResponse = Omit<
  Conversation,
  'createdAt' | 'updatedAt'
> & {
  created_at: string
  updated_at: string
}

export type CreateConversation = Omit<
  Conversation,
  'id' | 'createdAt' | 'updatedAt'
>
