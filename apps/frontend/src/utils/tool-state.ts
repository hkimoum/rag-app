import { formatValueAsText } from '@/utils/format-value'
import type { DynamicToolUIPart, ToolUIPart } from 'ai'
import { getToolName } from 'ai'

type ToolPart = ToolUIPart | DynamicToolUIPart

function isDenied(part: ToolPart) {
  return (
    part.state === 'output-denied' ||
    (part.state === 'approval-responded' && !part.approval.approved)
  )
}

export function describeToolState(
  part: ToolPart,
  streaming: boolean,
  stopped: boolean,
) {
  if (isDenied(part))
    return { verb: 'Denied', status: undefined, body: undefined }
  if (part.state === 'output-available')
    return {
      verb: 'Ran',
      status: undefined,
      body: formatValueAsText(part.output),
    }
  if (part.state === 'output-error')
    return {
      verb: 'Failed to run',
      status: 'error' as const,
      body: part.errorText,
    }
  if (stopped) return { verb: 'Stopped', status: undefined, body: undefined }
  if (streaming)
    return { verb: 'Running', status: 'running' as const, body: undefined }
  return { verb: 'Failed to run', status: 'error' as const, body: undefined }
}

const SEARCHED_PLACES: Partial<Record<string, string>> = {
  lookup_database: 'your documents',
  internet_search: 'the web',
}

const SEARCH_VERBS: Partial<Record<string, string>> = {
  Denied: 'Not allowed to search',
  Ran: 'Searched',
  'Failed to run': 'Failed to search',
  Stopped: 'Stopped searching',
  Running: 'Searching',
}

/** One line on what a tool call does; searches read as plain words. */
export function getToolTitle(part: ToolPart, verb: string): string {
  const toolName = getToolName(part)
  const place = SEARCHED_PLACES[toolName]
  if (!place) {
    const input = part.input ? ` with ${JSON.stringify(part.input)}` : ''
    return `${verb} ${toolName}${input}`
  }
  const query = (part.input as { query?: string } | undefined)?.query
  return `${SEARCH_VERBS[verb] ?? verb} ${place}${query ? ` for “${query}”` : ''}`
}
