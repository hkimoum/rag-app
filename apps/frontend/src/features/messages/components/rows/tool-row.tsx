import { CodeBlock, CodeBlockContent } from '@/components/ui/code-block'
import {
  TraceCollapsible,
  TraceCollapsibleContent,
  TraceCollapsibleTrigger,
  TraceIcon,
  TraceLine,
  TraceTitle,
} from '@/components/ui/trace'
import { describeToolState, getToolTitle } from '@/utils/tool-state'
import type { DynamicToolUIPart, ToolUIPart } from 'ai'
import { getToolName } from 'ai'
import { FileSearchIcon, GlobeIcon, TerminalIcon } from 'lucide-react'

function ToolIcon({ toolName }: { toolName: string }) {
  if (toolName === 'lookup_database') return <FileSearchIcon />
  if (toolName === 'internet_search') return <GlobeIcon />
  return <TerminalIcon />
}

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
        <ToolIcon toolName={getToolName(part)} />
      </TraceIcon>
      <TraceTitle>{getToolTitle(part, verb)}</TraceTitle>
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
