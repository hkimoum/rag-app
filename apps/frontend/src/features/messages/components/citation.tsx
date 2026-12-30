import { createContext, useContext } from 'react'
import {
  InlineCitation,
  InlineCitationCard,
  InlineCitationCardBody,
  InlineCitationCardTrigger,
  InlineCitationQuote,
  InlineCitationSource,
} from '#/components/inline-citation'
import type { CitedSource } from '#/features/messages/citations'

export const CitedSourcesContext = createContext<Map<number, CitedSource>>(
  new Map(),
)

/** Renders the `<citation ids="7,8">` tags that `groupMessageParts` puts in the text. */
export default function Citation({ ids = '' }: { ids?: string }) {
  const citedSources = useContext(CitedSourcesContext)
  const sources = ids
    .split(',')
    .map((id) => citedSources.get(Number(id)))
    .filter((source) => source !== undefined)
    .filter(
      (source, index, all) =>
        all.findIndex(({ number }) => number === source.number) === index,
    )
  if (sources.length === 0) return null

  return (
    <InlineCitation>
      <InlineCitationCard>
        <InlineCitationCardTrigger
          sources={sources.map(({ href }) => href)}
          aria-label={`Source: ${sources.map(({ title }) => title).join(', ')}`}
        >
          {sources.map(({ number }) => number).join(', ')}
        </InlineCitationCardTrigger>
        <InlineCitationCardBody>
          {sources.map(({ number, title, webUrl, quote }) => (
            <InlineCitationSource
              key={number}
              title={`${number}. ${title}`}
              url={webUrl}
            >
              <InlineCitationQuote className="line-clamp-4">
                {quote}
              </InlineCitationQuote>
            </InlineCitationSource>
          ))}
        </InlineCitationCardBody>
      </InlineCitationCard>
    </InlineCitation>
  )
}
