import { FilesIcon, SquarePenIcon } from 'lucide-react'
import {
  SidebarGroup,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
} from '#/components/ui/sidebar'
import { Link } from '@tanstack/react-router'

const ACTIVE_PROPS = {
  className: 'bg-sidebar-accent text-sidebar-accent-foreground font-medium',
}

export default function NavMain() {
  return (
    <SidebarGroup>
      <SidebarMenu className="gap-0.5">
        <SidebarMenuItem>
          <SidebarMenuButton
            tooltip="New conversation"
            render={
              <Link
                to="/"
                activeOptions={{ exact: true }}
                activeProps={ACTIVE_PROPS}
              />
            }
          >
            <SquarePenIcon />
            <span>New conversation</span>
          </SidebarMenuButton>
        </SidebarMenuItem>
        <SidebarMenuItem>
          <SidebarMenuButton
            tooltip="Documents"
            render={<Link to="/documents" activeProps={ACTIVE_PROPS} />}
          >
            <FilesIcon />
            <span>Documents</span>
          </SidebarMenuButton>
        </SidebarMenuItem>
      </SidebarMenu>
    </SidebarGroup>
  )
}
