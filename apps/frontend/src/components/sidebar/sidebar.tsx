import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarHeader,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
} from '#/components/ui/sidebar'
import ThemeToggle from '#/components/theme/theme-toggle.tsx'
import NavMain from '#/components/sidebar/nav-main'
import SidebarBrandTrigger from '#/components/sidebar/sidebar-trigger'
import { Link } from '@tanstack/react-router'
import { SquarePenIcon } from 'lucide-react'

export default function AppSidebar() {
  return (
    <Sidebar
      collapsible="icon"
      className="group-data-[collapsible=icon]:border-transparent group-data-[collapsible=icon]:*:data-[slot=sidebar-inner]:bg-background"
    >
      <SidebarHeader>
        <SidebarBrandTrigger />
      </SidebarHeader>
      <SidebarContent>
        <NavMain />
      </SidebarContent>
      <SidebarFooter>
        <SidebarMenu>
          <SidebarMenuItem>
            <ThemeToggle />
          </SidebarMenuItem>
        </SidebarMenu>
      </SidebarFooter>
    </Sidebar>
  )
}
