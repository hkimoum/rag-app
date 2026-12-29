import { useState } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { Trash2Icon } from 'lucide-react'
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from '#/components/ui/alert-dialog'
import { Button } from '#/components/ui/button'
import { deleteAttachmentMutationOptions } from '#/features/attachment/api/mutations'
import { attachmentsQueryOptions } from '#/features/attachment/api/queries'
import type { Attachment } from '#/features/attachment/attachment.type'

interface DeleteAttachmentButtonProps {
  attachment: Attachment
}

export default function DeleteAttachmentButton({
  attachment,
}: DeleteAttachmentButtonProps) {
  const [isOpen, setIsOpen] = useState(false)
  const queryClient = useQueryClient()
  const { mutate, reset, isPending, isError } = useMutation({
    ...deleteAttachmentMutationOptions,
    onSuccess: () => {
      setIsOpen(false)
      return queryClient.invalidateQueries({
        queryKey: attachmentsQueryOptions.queryKey,
      })
    },
  })

  function onOpenChange(open: boolean) {
    // Clears the error of an earlier attempt.
    if (open) reset()
    setIsOpen(open)
  }

  return (
    <AlertDialog open={isOpen} onOpenChange={onOpenChange}>
      <AlertDialogTrigger
        render={
          <Button
            variant="ghost"
            size="icon-sm"
            aria-label={`Delete ${attachment.title}`}
            disabled={isPending}
          >
            <Trash2Icon aria-hidden="true" />
          </Button>
        }
      />
      <AlertDialogContent>
        <AlertDialogHeader>
          <AlertDialogTitle>Delete this file?</AlertDialogTitle>
          <AlertDialogDescription className="wrap-anywhere">
            {attachment.title} will be permanently deleted. This cannot be
            undone.
          </AlertDialogDescription>
        </AlertDialogHeader>
        {isError && (
          <p role="alert" className="text-sm text-destructive">
            Failed to delete the file. Try again.
          </p>
        )}
        <AlertDialogFooter>
          <AlertDialogCancel>Cancel</AlertDialogCancel>
          <AlertDialogAction
            variant="destructive"
            disabled={isPending}
            onClick={() => mutate(attachment.id)}
          >
            Delete
          </AlertDialogAction>
        </AlertDialogFooter>
      </AlertDialogContent>
    </AlertDialog>
  )
}
