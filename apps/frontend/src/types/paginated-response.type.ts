export type PaginatedResponse<T> = {
  items: Array<T>
  total: number
  page: number
  size: number
}
