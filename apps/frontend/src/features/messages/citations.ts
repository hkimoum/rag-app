import type { MessagePart } from '#/features/messages/message.type'
import { getAttachmentDownloadUrl } from '#/features/attachment/api/api'
import { isToolUIPart } from 'ai'

export interface CitedSource {
  number: number
  title: string
  href: string
  webUrl?: string
  quote: string
}

interface SearchResult {
  title?: string | null
  content: string
  url?: string
  attachment_id?: string
}

export const CITATION_TAGS = { citation: ['ids'] }

export function writeCitationTag(referenceIds: number[]) {
  return `<citation ids="${referenceIds.join(',')}"></citation>`
}

export function readCitationIds(ids: string) {
  return ids.split(',').map(Number)
}

export function getReferenceIds(part: MessagePart): number[] {
  if (part.type !== 'text') return []
  const referenceIds = part.providerMetadata?.mistral.referenceIds
  return Array.isArray(referenceIds) ? (referenceIds as number[]) : []
}

export function getCitedSources(
  parts: MessagePart[],
): Map<number, CitedSource> {
  const searchResults: Partial<Record<string, SearchResult>> = Object.assign(
    {},
    ...parts
      .filter(isToolUIPart)
      .map((part) => part.output)
      .filter((output) => typeof output === 'object'),
  )
  const citedSources = new Map<number, CitedSource>()
  const numberByPage = new Map<string, number>()

  for (const referenceId of parts.flatMap(getReferenceIds)) {
    const result = searchResults[referenceId]
    const href = result && getHref(result)
    if (!href || citedSources.has(referenceId)) continue

    const title = result.title || href
    const page = `${href} ${title}`
    const number = numberByPage.get(page) ?? numberByPage.size + 1
    numberByPage.set(page, number)
    citedSources.set(referenceId, {
      number,
      title,
      href,
      webUrl: result.url,
      quote: result.content,
    })
  }
  return citedSources
}

function getHref({ url, attachment_id }: SearchResult): string | undefined {
  return attachment_id ? getAttachmentDownloadUrl(attachment_id) : url
}
