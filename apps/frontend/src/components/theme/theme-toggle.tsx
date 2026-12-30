'use client'

import { SidebarMenuButton, useSidebar } from '@/components/ui/sidebar'
import { ToggleGroup, ToggleGroupItem } from '@/components/ui/toggle-group'
import { MonitorIcon, MoonIcon, SunIcon } from 'lucide-react'
import { useTheme } from 'next-themes'
import { useSyncExternalStore } from 'react'

const THEMES = [
  { value: 'light', label: 'Light', icon: SunIcon },
  { value: 'dark', label: 'Dark', icon: MoonIcon },
  { value: 'system', label: 'System', icon: MonitorIcon },
] as const

const subscribeToNothing = () => () => {}

export default function ThemeToggle() {
  const { theme, setTheme } = useTheme()
  const { state, isMobile } = useSidebar()
  const isMounted = useSyncExternalStore(
    subscribeToNothing,
    () => true,
    () => false,
  )

  const activeIndex = Math.max(
    THEMES.findIndex((option) => option.value === theme),
    0,
  )
  const active = THEMES[activeIndex]
  const next = THEMES[(activeIndex + 1) % THEMES.length]
  const isExpanded = isMobile || state === 'expanded'

  if (isExpanded) {
    return (
      <ToggleGroup
        value={isMounted ? [active.value] : []}
        onValueChange={([selected]) => selected && setTheme(selected)}
        spacing={1}
        aria-label="Theme"
      >
        {THEMES.map((option) => (
          <ToggleGroupItem
            key={option.value}
            value={option.value}
            aria-label={option.label}
            className="hover:bg-sidebar-accent aria-pressed:bg-sidebar-accent"
          >
            <option.icon />
          </ToggleGroupItem>
        ))}
      </ToggleGroup>
    )
  }

  return (
    <SidebarMenuButton
      aria-label={`${active.label} theme, switch to ${next.label}`}
      tooltip={`${active.label} theme`}
      onClick={() => setTheme(next.value)}
      className="justify-center"
    >
      {isMounted ? <active.icon /> : null}
    </SidebarMenuButton>
  )
}
