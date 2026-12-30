import { Outlet, createRootRouteWithContext } from '@tanstack/react-router'
import type { QueryClient } from '@tanstack/react-query'

import { TanStackRouterDevtoolsPanel } from '@tanstack/react-router-devtools'
import { TanStackDevtools } from '@tanstack/react-devtools'

import '#/styles.css'
import { TooltipProvider } from '#/components/ui/tooltip'
import { SidebarInset, SidebarProvider } from '#/components/ui/sidebar'
import AppSidebar from '#/components/sidebar/sidebar'
import { getSidebarState } from '#/utils/sidebar-state'
import { ThemeProvider } from 'next-themes'
import { Toaster } from '#/components/ui/toast'

export const Route = createRootRouteWithContext<{
  queryClient: QueryClient
}>()({
  component: RootComponent,
})

function RootComponent() {
  return (
    <>
      <ThemeProvider
        attribute="class"
        defaultTheme="system"
        enableSystem
        disableTransitionOnChange
      >
        <TooltipProvider>
          <SidebarProvider defaultOpen={getSidebarState()}>
            <AppSidebar />
            <SidebarInset className="h-dvh min-w-0 overflow-hidden md:h-[calc(100dvh-1rem)]">
              <Outlet />
              <Toaster />
            </SidebarInset>
          </SidebarProvider>
        </TooltipProvider>
      </ThemeProvider>
      <TanStackDevtools
        config={{
          position: 'bottom-right',
        }}
        plugins={[
          {
            name: 'TanStack Router',
            render: <TanStackRouterDevtoolsPanel />,
          },
        ]}
      />
    </>
  )
}
