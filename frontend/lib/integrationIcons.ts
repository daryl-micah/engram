import {
  Github,
  MessageSquare,
  FileText,
  MessageCircle,
  GitBranch,
  Bug,
  Trello,
  CheckSquare,
  BookOpen,
  BarChart3,
  FileSpreadsheet,
  type LucideIcon
} from "lucide-react"

export const integrationIcons: Record<string, LucideIcon> = {
  github: Github,
  slack: MessageSquare,
  notion: FileText,
  discord: MessageCircle,
  gitlab: GitBranch,
  sentry: Bug,
  linear: Trello,
  jira: CheckSquare,
  confluence: BookOpen,
  datadog: BarChart3,
  google_docs: FileSpreadsheet,
}

export function getIntegrationIcon(name: string): LucideIcon {
  return integrationIcons[name.toLowerCase()] || FileText
}
