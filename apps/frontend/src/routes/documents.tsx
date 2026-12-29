import Documents from '#/features/attachment/components/documents'
import { createFileRoute } from '@tanstack/react-router'

export const Route = createFileRoute('/documents')({ component: Documents })
