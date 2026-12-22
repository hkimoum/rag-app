import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from '#/components/ui/tooltip'

interface TokenUsageProps {
  input: number
  output: number
  total: number
}

const compact = new Intl.NumberFormat(undefined, { notation: 'compact' })
const full = new Intl.NumberFormat()

export default function TokenUsage({ input, output, total }: TokenUsageProps) {
  return (
    <Tooltip>
      <TooltipTrigger className="text-xs text-muted-foreground tabular-nums">
        {compact.format(total)} tokens
      </TooltipTrigger>
      <TooltipContent className="flex flex-col gap-0.5 tabular-nums">
        <span>Input: {full.format(input)}</span>
        <span>Output: {full.format(output)}</span>
        <span>Total: {full.format(total)}</span>
      </TooltipContent>
    </Tooltip>
  )
}
