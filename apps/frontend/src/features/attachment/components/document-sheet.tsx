import { cn } from 'cn'

/** A drawn page. Its highlighted line means the document is ready to be searched. */
export default function DocumentSheet({
  isSearchable,
}: {
  isSearchable: boolean
}) {
  return (
    <div
      aria-hidden="true"
      className="flex h-34 justify-center overflow-hidden rounded-xl bg-muted pt-4.5"
    >
      <div className="relative w-22">
        <div className="h-40 border border-border bg-paper [clip-path:polygon(0_0,calc(100%-18px)_0,100%_18px,100%_100%,0_100%)]" />
        <div className="absolute top-0 right-0 size-4.5 bg-paper-line [clip-path:polygon(0_0,0_100%,100%_100%)]" />
        <div
          className={cn(
            'absolute inset-x-3.5 top-5 flex flex-col gap-2.5 *:h-1.25 *:rounded-xs *:bg-paper-line',
            !isSearchable && 'opacity-50',
          )}
        >
          <span className="w-1/2" />
          <span />
          <span
            className={cn('-mx-1 h-2.25!', isSearchable && 'bg-highlight!')}
          />
          <span />
          <span className="w-2/3" />
        </div>
      </div>
    </div>
  )
}
