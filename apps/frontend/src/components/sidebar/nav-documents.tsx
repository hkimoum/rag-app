import { FilesIcon } from 'lucide-react'
import {
  SidebarGroup,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
} from '#/components/ui/sidebar'
import { Link } from '@tanstack/react-router'

export default function NavDocuments() {
  return (
    <SidebarGroup>
      <SidebarMenu>
        <SidebarMenuItem>
          <SidebarMenuButton
            tooltip="Documents"
            render={
              <Link
                to="/documents"
                activeProps={{
                  className:
                    'bg-sidebar-accent text-sidebar-accent-foreground font-medium',
                }}
              />
            }
          >
            <FilesIcon />
            <span>Documents</span>
          </SidebarMenuButton>
        </SidebarMenuItem>
      </SidebarMenu>
    </SidebarGroup>
  )
}
