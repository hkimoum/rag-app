import type { MessagePart } from '#/features/messages/message.type'
import { getReferenceIds } from '#/features/messages/citations'
import { isToolUIPart } from 'ai'

const HIDDEN_PART_TYPES = new Set([
  'step-start',
  'source-url',
  'source-document',
  'data-non-standard',
])

export type MessageBlock =
  { kind: 'trace'; parts: MessagePart[] } | { kind: 'part'; part: MessagePart }

function isTracePart(part: MessagePart) {
  return (
    part.type === 'reasoning' ||
    part.type === 'data-todos' ||
    isToolUIPart(part)
  )
}

/** Puts the citations of a text part in its markdown, where `Citation` renders them. */
function withCitationTag(part: MessagePart): MessagePart {
  const referenceIds = getReferenceIds(part)
  if (part.type !== 'text' || referenceIds.length === 0) return part
  return {
    ...part,
    text: `${part.text}<citation ids="${referenceIds.join(',')}"></citation>`,
  }
}

function mergeConsecutiveTextParts(parts: MessagePart[]) {
  const mergedParts: MessagePart[] = []
  for (const part of parts) {
    const lastPart = mergedParts.at(-1)
    if (part.type === 'text' && lastPart?.type === 'text')
      mergedParts[mergedParts.length - 1] = {
        ...lastPart,
        text: lastPart.text + part.text,
      }
    else mergedParts.push(part)
  }
  return mergedParts
}

export function groupMessageParts(parts: MessagePart[]): MessageBlock[] {
  const blocks: MessageBlock[] = []
  const visibleParts = parts
    .filter((part) => !HIDDEN_PART_TYPES.has(part.type))
    .map(withCitationTag)
  for (const part of mergeConsecutiveTextParts(visibleParts)) {
    const lastBlock = blocks.at(-1)
    if (isTracePart(part) && lastBlock?.kind === 'trace')
      lastBlock.parts.push(part)
    else if (isTracePart(part)) blocks.push({ kind: 'trace', parts: [part] })
    else blocks.push({ kind: 'part', part })
  }
  return blocks
}
