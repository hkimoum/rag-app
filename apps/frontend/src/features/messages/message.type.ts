import type { UIMessage } from 'ai'

export interface Todo {
  content: string
  status: 'pending' | 'in_progress' | 'completed'
}

export interface MessageMetadata {
  model?: string
  stopped?: boolean
  usage?: {
    input_tokens?: number
    output_tokens?: number
    total_tokens?: number
  }
}

export type MessageDataParts = {
  todos: Array<Todo>
  'non-standard': unknown
}

export type Message = UIMessage<MessageMetadata, MessageDataParts> & {
  createdAt?: Date
}
export type MessagePart = Message['parts'][number]

export type MessageResponse = {
  id: string
  role: string
  content: string
  created_at: string
}
