'use client'

import { CheckIcon, CopyIcon } from 'lucide-react'
import { useEffect, useState } from 'react'
import MessageAction from '#/features/messages/components/actions/message-action'

export default function CopyMessageAction({ message }: { message: string }) {
  const [copied, setCopied] = useState(false)

  useEffect(() => {
    if (!copied) {
      return
    }

    const timeout = setTimeout(() => setCopied(false), 2000)
    return () => clearTimeout(timeout)
  }, [copied])

  return (
    <MessageAction
      label={copied ? 'Copied' : 'Copy'}
      onClick={() => {
        navigator.clipboard.writeText(message)
        setCopied(true)
      }}
    >
      {copied ? <CheckIcon /> : <CopyIcon />}
    </MessageAction>
  )
}
