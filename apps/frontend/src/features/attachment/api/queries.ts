import { infiniteQueryOptions } from '@tanstack/react-query'
import { getAttachments } from '#/features/attachment/api/api'

export const attachmentsQueryOptions = infiniteQueryOptions({
  queryKey: ['attachments'],
  queryFn: ({ pageParam }) => getAttachments(pageParam),
  initialPageParam: 1,
  getNextPageParam: ({ page, size, total }) =>
    page * size < total ? page + 1 : undefined,
})
