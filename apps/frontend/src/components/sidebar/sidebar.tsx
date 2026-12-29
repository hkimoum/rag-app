import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarHeader,
  SidebarMenu,
  SidebarMenuItem,
} from '#/components/ui/sidebar'
import ThemeToggle from '#/components/theme/theme-toggle.tsx'
import NavDocuments from '#/components/sidebar/nav-documents'
import NavMain from '#/components/sidebar/nav-main'
import SidebarBrandTrigger from '#/components/sidebar/sidebar-trigger'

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
        <NavDocuments />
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
