export function getSidebarState() {
  return (
    document.cookie
      .split('; ')
      .find((row) => row.startsWith('sidebar_state='))
      ?.split('=')[1] !== 'false'
  )
}
