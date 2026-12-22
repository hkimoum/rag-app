import { Markdown } from '@/components/markdown'
import { Message, MessageContent, MessageFooter } from '@/components/ui/message'
import { MessageScrollerItem } from '@/components/ui/message-scroller'
import { Source, SourceContent, SourceTrigger } from '@/components/ui/source'
import { Trace } from '@/components/ui/trace'
import { getMessageText } from '@/lib/ai'
import { groupMessageParts } from '@/utils/group-message-parts'
import { isToolUIPart } from 'ai'
import { RefreshCcwIcon } from 'lucide-react'
import MessageAction from '#/features/messages/components/actions/message-action'
import FeedbackMessageAction from '#/features/messages/components/actions/feedback-message-action'
import CopyMessageAction from '#/features/messages/components/actions/copy-message-action'
import type {
  MessagePart,
  Message as MessageType,
} from '#/features/messages/message.type'
import { formatMessageTime } from '#/features/messages/utils'
import ReasoningRow from '#/features/messages/components/rows/reasoning-row'
import PlanRow from '#/features/messages/components/rows/plan-row'
import ToolRow from '#/features/messages/components/rows/tool-row'

import { Bubble, BubbleContent } from '#/components/ui/bubble'
import TokenUsage from '#/components/ai/token-usage'

function TracePart({
  part,
  running,
  stopped,
}: {
  part: MessagePart
  running: boolean
  stopped: boolean
}) {
  if (part.type === 'reasoning')
    return (
      <ReasoningRow
        text={part.text}
        running={running && part.state === 'streaming'}
      />
    )
  if (part.type === 'data-todos')
    return <PlanRow todos={part.data} streaming={running} />
  if (isToolUIPart(part))
    return <ToolRow part={part} streaming={running} stopped={stopped} />
  return null
}

function PartBlock({ part }: { part: MessagePart }) {
  if (part.type === 'text')
    return part.text ? <Markdown>{part.text}</Markdown> : null
  if (part.type === 'file' && part.mediaType.startsWith('image/')) {
    return (
      <img
        src={part.url}
        alt={part.filename ?? 'Generated image'}
        className="max-w-full rounded-lg"
      />
    )
  }
  if (part.type === 'file') {
    return (
      <a
        href={part.url}
        download={part.filename}
        className="text-sm underline underline-offset-4"
      >
        {part.filename ?? 'Download file'}
      </a>
    )
  }
  return null
}

interface AssistantMessageItemProps {
  message: MessageType
  isStreaming: boolean
  regenerate: () => void
}

export default function AssistantMessage({
  message,
  isStreaming,
  regenerate,
}: AssistantMessageItemProps) {
  const sources = message.parts
    .filter((part) => part.type === 'source-url')
    .filter(
      (part, index, all) =>
        all.findIndex((other) => other.url === part.url) === index,
    )
  const blocks = groupMessageParts(message.parts)
  if (blocks.length === 0 && sources.length === 0) return null

  return (
    <MessageScrollerItem messageId={message.id}>
      <Message>
        <MessageContent className="gap-3">
          {/* wrapper shrink-wraps the bubble so the footer spans exactly the bubble width */}
          <div className="flex w-fit max-w-[80%] flex-col gap-3">
            <Bubble variant="default" className="max-w-full">
              <BubbleContent>
                {blocks.map((block, index) =>
                  block.kind === 'trace' ? (
                    <Trace key={index}>
                      {block.parts.map((part, partIndex) => (
                        <TracePart
                          key={partIndex}
                          part={part}
                          running={isStreaming}
                          stopped={message.metadata?.stopped === true}
                        />
                      ))}
                    </Trace>
                  ) : (
                    <PartBlock key={index} part={block.part} />
                  ),
                )}
                <div className="mt-2 justify-end">
                  {message.metadata?.usage && (
                    <TokenUsage
                      total={message.metadata.usage.total_tokens ?? 0}
                      input={message.metadata.usage.input_tokens ?? 0}
                      output={message.metadata.usage.output_tokens ?? 0}
                    />
                  )}
                </div>
              </BubbleContent>
            </Bubble>
            {sources.length > 0 && (
              <div className="flex w-0 min-w-full flex-wrap gap-2">
                {sources.map((source) => (
                  <Source href={source.url} key={source.url}>
                    <SourceTrigger showFavicon />
                    <SourceContent
                      title={source.title ?? 'Source'}
                      description=""
                    />
                  </Source>
                ))}
              </div>
            )}
            <MessageFooter className="w-full justify-between gap-3 px-0">
              <time
                className="leading-none"
                dateTime={message.metadata?.createdAt}
              >
                {message.metadata?.createdAt &&
                  formatMessageTime(message.metadata.createdAt)}
              </time>
              <section className="flex items-center">
                <CopyMessageAction message={getMessageText(message)} />
                <FeedbackMessageAction />
                <MessageAction
                  onClick={regenerate}
                  label="Retry"
                  disabled={isStreaming}
                >
                  <RefreshCcwIcon />
                </MessageAction>
              </section>
            </MessageFooter>
          </div>
        </MessageContent>
      </Message>
    </MessageScrollerItem>
  )
}
