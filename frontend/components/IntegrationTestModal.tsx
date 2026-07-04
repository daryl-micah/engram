"use client"

import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import { CheckCircle2, XCircle } from "lucide-react"

interface IntegrationTestModalProps {
  open: boolean
  onClose: () => void
  integrationName: string
  success: boolean
  message: string
}

export function IntegrationTestModal({
  open,
  onClose,
  integrationName,
  success,
  message
}: IntegrationTestModalProps) {
  return (
    <Dialog open={open} onOpenChange={onClose}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2">
            {success ? (
              <CheckCircle2 className="h-5 w-5 text-green-500" />
            ) : (
              <XCircle className="h-5 w-5 text-red-500" />
            )}
            {integrationName} Connection Test
          </DialogTitle>
          <DialogDescription>
            {success ? "Connection successful" : "Connection failed"}
          </DialogDescription>
        </DialogHeader>
        <div className="py-4">
          <p className="text-sm text-muted-foreground">{message}</p>
        </div>
      </DialogContent>
    </Dialog>
  )
}
