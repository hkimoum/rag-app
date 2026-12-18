import { formatValueAsText } from '@/utils/format-value'
import type { DynamicToolUIPart, ToolUIPart } from 'ai'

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
