"use client"

import { useEffect } from "react"
import { X } from "lucide-react"

interface Props {
  message: string
  onDismiss: () => void
}

export default function Toast({ message, onDismiss }: Props) {
  useEffect(() => {
    const timer = setTimeout(onDismiss, 5000)
    return () => clearTimeout(timer)
  }, [onDismiss])

  return (
    <div className="fixed top-4 right-4 z-50 bg-red-500/10 border border-red-500/30 text-red-400 text-sm px-4 py-3 rounded-lg shadow-xl flex items-center gap-3 animate-in">
      <span>{message}</span>
      <button onClick={onDismiss} className="hover:text-red-300 transition-colors">
        <X className="w-4 h-4" />
      </button>
    </div>
  )
}
