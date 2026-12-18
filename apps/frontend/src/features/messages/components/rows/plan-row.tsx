import {
  Trace,
  TraceCollapsible,
  TraceCollapsibleContent,
  TraceCollapsibleTrigger,
  TraceDescription,
  TraceIcon,
  TraceLine,
  TraceTitle,
} from '@/components/ui/trace'
import type { Todo } from '@/features/messages/message.type'
import {
  CircleCheckIcon,
  CircleDotIcon,
  CircleIcon,
  RouteIcon,
} from 'lucide-react'

const TODO_ICONS = {
  completed: <CircleCheckIcon />,
  in_progress: <CircleDotIcon />,
  pending: <CircleIcon />,
}

function todoLineStatus(todo: Todo, streaming: boolean) {
  if (todo.status === 'pending') return 'pending'
  if (todo.status === 'in_progress' && streaming) return 'running'
  return undefined
}

export default function PlanRow({
  todos,
  streaming,
}: {
  todos: Todo[]
  streaming: boolean
}) {
  const done = todos.filter((todo) => todo.status === 'completed').length
  const running = streaming && done < todos.length

  return (
    <TraceCollapsible defaultOpen>
      <TraceCollapsibleTrigger>
        <TraceLine status={running ? 'running' : undefined}>
          <TraceIcon>
            <RouteIcon />
          </TraceIcon>
          <TraceTitle>Plan</TraceTitle>
          <TraceDescription>
            {done} of {todos.length} done
          </TraceDescription>
        </TraceLine>
      </TraceCollapsibleTrigger>
      <TraceCollapsibleContent>
        <Trace>
          {todos.map((todo, index) => (
            <TraceLine key={index} status={todoLineStatus(todo, streaming)}>
              <TraceIcon>{TODO_ICONS[todo.status]}</TraceIcon>
              <TraceTitle>{todo.content}</TraceTitle>
            </TraceLine>
          ))}
        </Trace>
      </TraceCollapsibleContent>
    </TraceCollapsible>
  )
}
