"use client"

import { useState } from "react"
import { motion } from "framer-motion"
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card"
import { Switch } from "@/components/ui/switch"
import { Button } from "@/components/ui/button"
import { StatusBadge } from "@/components/StatusBadge"
import { getIntegrationIcon } from "@/lib/integrationIcons"
import { Play } from "lucide-react"

interface IntegrationCardProps {
  name: string
  displayName: string
  status: "configured" | "missing" | "error"
  enabled: boolean
  mockMode: boolean
  onToggle: () => void
  onTest: () => void
}

export function IntegrationCard({
  name,
  displayName,
  status,
  enabled,
  mockMode,
  onToggle,
  onTest
}: IntegrationCardProps) {
  const [isToggling, setIsToggling] = useState(false)
  const Icon = getIntegrationIcon(name)

  const handleToggle = async () => {
    setIsToggling(true)
    await onToggle()
    setIsToggling(false)
  }

  const canToggle = !mockMode && status === "configured"

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
    >
      <Card className="relative overflow-hidden">
        <CardHeader>
          <div className="flex items-start justify-between">
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-lg bg-muted">
                <Icon className="h-5 w-5" />
              </div>
              <div>
                <CardTitle className="text-base">{displayName}</CardTitle>
                <CardDescription className="text-sm">{name}</CardDescription>
              </div>
            </div>
            <StatusBadge status={status} mockMode={mockMode} />
          </div>
        </CardHeader>
        <CardContent>
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Switch
                checked={enabled}
                onCheckedChange={handleToggle}
                disabled={!canToggle || isToggling}
              />
              <span className="text-sm text-muted-foreground">
                {enabled ? "Enabled" : "Disabled"}
              </span>
            </div>
            <Button
              variant="outline"
              size="sm"
              onClick={onTest}
              disabled={status === "missing" || mockMode}
              className="gap-2"
            >
              <Play className="h-3 w-3" />
              Test
            </Button>
          </div>
        </CardContent>
      </Card>
    </motion.div>
  )
}
