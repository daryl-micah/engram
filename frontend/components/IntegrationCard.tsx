"use client"

import { useState } from "react"
import { motion } from "framer-motion"
import { Play, Loader2 } from "lucide-react"
import { StatusBadge } from "@/components/StatusBadge"
import { getIntegrationMeta } from "@/lib/integrationIcons"

interface IntegrationCardProps {
  name: string
  displayName: string
  status: "configured" | "missing" | "error"
  enabled: boolean
  mockMode: boolean
  index?: number
  onToggle: () => void | Promise<void>
  onTest: () => void
}

export function IntegrationCard({
  name,
  displayName,
  status,
  enabled,
  mockMode,
  index = 0,
  onToggle,
  onTest,
}: IntegrationCardProps) {
  const [isToggling, setIsToggling] = useState(false)
  const [testing, setTesting] = useState(false)
  const { icon: Icon, color } = getIntegrationMeta(name)

  const handleToggle = async () => {
    setIsToggling(true)
    await onToggle()
    setIsToggling(false)
  }

  const handleTest = async () => {
    setTesting(true)
    await onTest()
    setTesting(false)
  }

  const canToggle = !mockMode && status === "configured"

  return (
    <motion.div
      initial={{ opacity: 0, y: 18 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, delay: Math.min(index * 0.04, 0.4), ease: [0.22, 1, 0.36, 1] }}
      whileHover={{ y: -3 }}
      className="group relative overflow-hidden rounded-2xl glass p-5 transition-shadow duration-300 hover:shadow-glow"
    >
      {/* hover glow following the accent color */}
      <div
        className="pointer-events-none absolute -right-8 -top-8 h-24 w-24 rounded-full opacity-0 blur-2xl transition-opacity duration-300 group-hover:opacity-40"
        style={{ background: color }}
      />

      <div className="relative flex items-start justify-between">
        <div className="flex items-center gap-3">
          <div
            className="grid h-11 w-11 place-items-center rounded-xl ring-1 ring-inset ring-white/10"
            style={{ background: `linear-gradient(140deg, ${color}33, ${color}12)` }}
          >
            <Icon className="h-5 w-5" style={{ color }} />
          </div>
          <div>
            <h3 className="text-[15px] font-semibold leading-tight">{displayName}</h3>
            <p className="text-xs text-muted-foreground">{name}</p>
          </div>
        </div>
        <StatusBadge status={status} mockMode={mockMode} />
      </div>

      <div className="relative mt-6 flex items-center justify-between">
        <button
          type="button"
          role="switch"
          aria-checked={enabled}
          onClick={canToggle && !isToggling ? handleToggle : undefined}
          disabled={!canToggle || isToggling}
          className={`flex items-center gap-2.5 ${canToggle ? "cursor-pointer" : "cursor-not-allowed"}`}
        >
          <span
            className={`relative inline-flex h-5 w-9 shrink-0 items-center rounded-full transition-colors ${
              enabled ? "bg-gradient-to-r from-brand-violet to-brand-indigo" : "bg-white/10"
            } ${!canToggle ? "opacity-50" : ""}`}
          >
            <motion.span
              layout
              transition={{ type: "spring", stiffness: 500, damping: 32 }}
              className={`ml-0.5 grid h-4 w-4 place-items-center rounded-full bg-white shadow ${
                enabled ? "translate-x-4" : "translate-x-0"
              } transition-transform`}
            >
              {isToggling && <Loader2 className="h-2.5 w-2.5 animate-spin text-brand-violet" />}
            </motion.span>
          </span>
          <span className="text-sm text-muted-foreground">{enabled ? "Enabled" : "Disabled"}</span>
        </button>

        <button
          onClick={handleTest}
          disabled={status === "missing" || mockMode || testing}
          className="flex items-center gap-1.5 rounded-lg border border-white/10 bg-white/[0.03] px-3 py-1.5 text-xs font-medium transition-colors hover:border-brand-violet/50 hover:text-white disabled:cursor-not-allowed disabled:opacity-40"
        >
          {testing ? <Loader2 className="h-3 w-3 animate-spin" /> : <Play className="h-3 w-3" />}
          Test
        </button>
      </div>
    </motion.div>
  )
}
