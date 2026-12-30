import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarHeader,
  SidebarMenu,
  SidebarMenuItem,
} from '#/components/ui/sidebar'
import ThemeToggle from '#/components/theme/theme-toggle.tsx'
import NavConversations from '#/components/sidebar/nav-conversations'
import NavMain from '#/components/sidebar/nav-main'
import SidebarBrandTrigger from '#/components/sidebar/sidebar-trigger'

export default function AppSidebar() {
  return (
    <Sidebar variant="inset" collapsible="icon">
      <SidebarHeader>
        <SidebarBrandTrigger />
      </SidebarHeader>
      <SidebarContent>
        <NavMain />
        <NavConversations />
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
