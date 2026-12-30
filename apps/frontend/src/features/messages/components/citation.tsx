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
          className="h-4.5 min-w-4.5 justify-center rounded-full border-transparent bg-highlight px-1.5 align-middle font-sans text-[11px] font-semibold text-highlight-foreground hover:border-transparent hover:text-highlight-foreground hover:ring-2 hover:ring-primary focus-visible:ring-2 focus-visible:ring-primary"
          aria-label={`Source: ${sources.map(({ title }) => title).join(', ')}`}
        >
          {sources.map(({ number }) => number).join(', ')}
        </InlineCitationCardTrigger>
        <InlineCitationCardBody>
          {sources.map(({ number, title, webUrl, quote }) => (
            <InlineCitationSource key={number} title={title} url={webUrl}>
              <InlineCitationQuote className="line-clamp-4">
                <mark className="bg-highlight box-decoration-clone px-0.5 text-highlight-foreground not-italic">
                  {quote}
                </mark>
              </InlineCitationQuote>
            </InlineCitationSource>
          ))}
        </InlineCitationCardBody>
      </InlineCitationCard>
    </InlineCitation>
  )
}
