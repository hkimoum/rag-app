import { infiniteQueryOptions } from '@tanstack/react-query'
import { getAttachments } from '#/features/attachment/api/api'

export const attachmentsQueryOptions = infiniteQueryOptions({
  queryKey: ['attachments'],
  queryFn: ({ pageParam }) => getAttachments(pageParam),
  initialPageParam: 1,
  getNextPageParam: ({ page, size, total }) =>
    page * size < total ? page + 1 : undefined,
  // Embedding ends on the server, so ask again until no document is waiting for it.
  refetchInterval: ({ state }) =>
    state.data?.pages.some((page) =>
      page.items.some(({ status }) => status === 'embedding'),
    )
      ? 2000
      : false,
})
