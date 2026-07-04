import { Badge } from "@/components/ui/badge"
import { cn } from "@/lib/utils"

type Status = "configured" | "missing" | "error" | "mock"

interface StatusBadgeProps {
  status: Status
  mockMode?: boolean
}

export function StatusBadge({ status, mockMode = false }: StatusBadgeProps) {
  // If mock mode, show purple mock badge
  if (mockMode) {
    return (
      <Badge variant="outline" className={cn(
        "border-purple-500/50 bg-purple-500/10 text-purple-400"
      )}>
        MOCK MODE
      </Badge>
    )
  }

  // Otherwise show status-based badge
  const variants = {
    configured: {
      className: "border-green-500/50 bg-green-500/10 text-green-400",
      label: "Configured"
    },
    missing: {
      className: "border-gray-500/50 bg-gray-500/10 text-gray-400",
      label: "Not Configured"
    },
    error: {
      className: "border-red-500/50 bg-red-500/10 text-red-400",
      label: "Error"
    },
    mock: {
      className: "border-purple-500/50 bg-purple-500/10 text-purple-400",
      label: "Mock"
    }
  }

  const variant = variants[status]

  return (
    <Badge variant="outline" className={cn(variant.className)}>
      {variant.label}
    </Badge>
  )
}
