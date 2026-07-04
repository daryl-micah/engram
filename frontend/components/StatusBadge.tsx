type Status = "configured" | "missing" | "error" | "mock"

interface StatusBadgeProps {
  status: Status
  mockMode?: boolean
}

const styles: Record<string, { className: string; label: string; dot: string }> = {
  configured: {
    className: "border-emerald-500/40 bg-emerald-500/10 text-emerald-300",
    label: "Configured",
    dot: "bg-emerald-400",
  },
  missing: {
    className: "border-white/10 bg-white/[0.03] text-muted-foreground",
    label: "Not set up",
    dot: "bg-zinc-500",
  },
  error: {
    className: "border-red-500/40 bg-red-500/10 text-red-300",
    label: "Error",
    dot: "bg-red-400",
  },
  mock: {
    className: "border-brand-magenta/40 bg-brand-magenta/10 text-fuchsia-300",
    label: "Mock mode",
    dot: "bg-fuchsia-400",
  },
}

export function StatusBadge({ status, mockMode = false }: StatusBadgeProps) {
  const s = styles[mockMode ? "mock" : status]

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-[11px] font-medium ${s.className}`}
    >
      <span className={`h-1.5 w-1.5 rounded-full ${s.dot}`} />
      {s.label}
    </span>
  )
}
