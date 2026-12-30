import type { MessagePart } from '#/features/messages/message.type'
import { getAttachmentDownloadUrl } from '#/features/attachment/api/api'
import { isToolUIPart } from 'ai'

export interface CitedSource {
  /** Position among the sources this answer cites, starting at 1. */
  number: number
  title: string
  /** Opens the source: the web page, or the download of an uploaded document. */
  href: string
  /** Only web pages have one to show; uploaded documents are private. */
  webUrl?: string
  quote: string
}

/** One entry of a search tool result, keyed there by its reference id. */
interface SearchResult {
  title?: string | null
  content: string
  url?: string
  attachment_id?: string
}

export function getReferenceIds(part: MessagePart): number[] {
  if (part.type !== 'text') return []
  const referenceIds = part.providerMetadata?.mistral.referenceIds
  return Array.isArray(referenceIds) ? (referenceIds as number[]) : []
}

/**
 * The sources an answer cites, by reference id. Ids that no search of this
 * answer returned are left out, so they show no marker.
 */
export function getCitedSources(
  parts: MessagePart[],
): Map<number, CitedSource> {
  // A search that found nothing returns a sentence instead of results.
  const searchResults: Partial<Record<string, SearchResult>> = Object.assign(
    {},
    ...parts
      .filter(isToolUIPart)
      .map((part) => part.output)
      .filter((output) => typeof output === 'object'),
  )
  const citedSources = new Map<number, CitedSource>()
  // Two passages of the same page share a number.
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
