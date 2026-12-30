import { cn } from 'cn'
import { SidebarTrigger } from '@/components/ui/sidebar'

interface ConversationHeaderProps {
  title: string
  className?: string
}

/** The bar at the top of a page. On a phone it also opens the sidebar. */
export default function ConversationHeader({
  title,
  className,
}: ConversationHeaderProps) {
  return (
    <header
      className={cn(
        'page-column flex h-14 shrink-0 items-center gap-3',
        className,
      )}
    >
      <SidebarTrigger className="md:hidden" />
      <h1 className="truncate text-sm font-semibold" title={title}>
        {title}
      </h1>
    </header>
  )
}
