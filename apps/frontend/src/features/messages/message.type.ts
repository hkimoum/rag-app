import type { UIMessage } from 'ai'

export interface Todo {
  content: string
  status: 'pending' | 'in_progress' | 'completed'
}

export type IsoDateTime = string

export type Feedback = 'neutral' | 'positive' | 'negative'

export interface TokenUsage {
  input_tokens: number
  output_tokens: number
  total_tokens: number
}

export interface MessageMetadata {
  model?: string
  stopped?: boolean
  createdAt?: IsoDateTime
  usage?: Partial<TokenUsage>
  feedback?: Feedback
}

export interface MessageMetadataResponse {
  model: string | null
  usage: TokenUsage | null
}

export type MessageDataParts = {
  todos: Array<Todo>
  'non-standard': unknown
}

export type Message = UIMessage<MessageMetadata, MessageDataParts>
export type MessagePart = Message['parts'][number]

export type MessageResponse = {
  id: string
  role: string
  content: string
  parts: Message['parts']
  created_at: string
  metadata: MessageMetadataResponse | null
  feedback: Feedback
}
