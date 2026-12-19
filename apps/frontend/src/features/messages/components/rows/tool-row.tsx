import { CodeBlock, CodeBlockContent } from '@/components/ui/code-block'
import {
  TraceCollapsible,
  TraceCollapsibleContent,
  TraceCollapsibleTrigger,
  TraceIcon,
  TraceLine,
  TraceTitle,
} from '@/components/ui/trace'
import { describeToolState } from '@/utils/tool-state'
import type { DynamicToolUIPart, ToolUIPart } from 'ai'
import { getToolName } from 'ai'
import { TerminalIcon } from 'lucide-react'

export default function ToolRow({
  part,
  streaming,
  stopped,
}: {
  part: ToolUIPart | DynamicToolUIPart
  streaming: boolean
  stopped: boolean
}) {
  const { verb, status, body } = describeToolState(part, streaming, stopped)
  const line = (
    <TraceLine status={status}>
      <TraceIcon>
        <TerminalIcon />
      </TraceIcon>
      <TraceTitle>
        {verb} {getToolName(part)}
        {part.input ? ` with ${JSON.stringify(part.input)}` : ''}
      </TraceTitle>
    </TraceLine>
  )

  if (body === undefined) return line

  return (
    <TraceCollapsible defaultOpen={part.state === 'output-error'}>
      <TraceCollapsibleTrigger>{line}</TraceCollapsibleTrigger>
      <TraceCollapsibleContent>
        <CodeBlock size="sm">
          <CodeBlockContent wrap className="max-h-64">
            {body}
          </CodeBlockContent>
        </CodeBlock>
      </TraceCollapsibleContent>
    </TraceCollapsible>
  )
}
