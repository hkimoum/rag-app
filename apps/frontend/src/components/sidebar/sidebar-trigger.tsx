import type * as React from 'react'
import { PanelLeftCloseIcon } from 'lucide-react'

import RagIcon from '#/assets/icon.svg'
import BrandLogo from '#/components/brand-logo'
import { Button } from '#/components/ui/button'
import { useSidebar } from '#/components/ui/sidebar'
import { cn } from 'cn'

export default function SidebarBrandTrigger({
  className,
  onClick,
  ...props
}: React.ComponentProps<typeof Button>) {
  const { toggleSidebar, open, openMobile, isMobile } = useSidebar()
  const isOpen = isMobile ? openMobile : open

  return (
    <Button
      data-sidebar="trigger"
      data-slot="sidebar-trigger"
      variant="ghost"
      size={isOpen ? 'default' : 'icon'}
      className={cn(
        !isOpen &&
          'rounded-md hover:bg-sidebar-accent hover:text-sidebar-accent-foreground',
        className,
      )}
      onClick={(event) => {
        onClick?.(event)
        toggleSidebar()
      }}
      {...props}
    >
      {isOpen ? (
        <span className="flex w-full items-center justify-between">
          <BrandLogo />
          <PanelLeftCloseIcon />
        </span>
      ) : (
        <img src={RagIcon} alt="" className="size-4" />
      )}
      <span className="sr-only">Toggle Sidebar</span>
    </Button>
  )
}
