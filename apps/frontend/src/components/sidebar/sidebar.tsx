import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarHeader,
  SidebarMenu,
  SidebarMenuItem,
  SidebarTrigger,
} from '#/components/ui/sidebar'
import ThemeToggle from '#/components/theme/theme-toggle.tsx'

export default function AppSidebar() {
  return (
    <Sidebar
      collapsible="icon"
      className="group-data-[collapsible=icon]:border-transparent group-data-[collapsible=icon]:*:data-[slot=sidebar-inner]:bg-background"
    >
      <SidebarHeader>
        <SidebarTrigger />
      </SidebarHeader>
      <SidebarContent />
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
