import {
  Code2,
  Hash,
  NotebookText,
  MessageCircle,
  GitMerge,
  ShieldAlert,
  ListChecks,
  SquareCheckBig,
  BookText,
  Activity,
  FileType2,
  Boxes,
  type LucideIcon,
} from "lucide-react"

interface IconMeta {
  icon: LucideIcon
  /** accent color used for the gradient tile */
  color: string
}

export const integrationMeta: Record<string, IconMeta> = {
  github: { icon: Code2, color: "#8b95a7" },
  slack: { icon: Hash, color: "#e01e5a" },
  notion: { icon: NotebookText, color: "#cbd0d6" },
  discord: { icon: MessageCircle, color: "#5865f2" },
  gitlab: { icon: GitMerge, color: "#fc6d26" },
  sentry: { icon: ShieldAlert, color: "#8b5cf6" },
  linear: { icon: ListChecks, color: "#5e6ad2" },
  jira: { icon: SquareCheckBig, color: "#2684ff" },
  confluence: { icon: BookText, color: "#2684ff" },
  datadog: { icon: Activity, color: "#7c3aed" },
  google_docs: { icon: FileType2, color: "#4285f4" },
}

export function getIntegrationMeta(name: string): IconMeta {
  return integrationMeta[name.toLowerCase()] || { icon: Boxes, color: "#8b8fa8" }
}

// Backwards-compatible helper
export function getIntegrationIcon(name: string): LucideIcon {
  return getIntegrationMeta(name).icon
}
