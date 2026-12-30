import { Skeleton } from '#/components/ui/skeleton'

export default function ConversationsLoading() {
  return (
    <section className="space-y-2 mt-2">
      {Array.from({ length: 13 }, (_, i) => (
        <Skeleton key={i} className="h-8 bg-sidebar-accent" />
      ))}
    </section>
  )
}
