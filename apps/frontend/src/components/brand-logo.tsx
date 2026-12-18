import RagIcon from '#/assets/icon.svg'

export default function BrandLogo({
  className = '',
}: {
  className?: string
}) {
  return (
    <span
      className={`inline-flex items-center gap-2.5 ${className}`}
      aria-label="RagIT"
    >
      <img src={RagIcon} alt="" className="size-4 shrink-0" />
      <span className="font-[Orbitron] text-2xl font-bold tracking-[0.08em] text-foreground">
        RAGIT
      </span>
    </span>
  )
}
