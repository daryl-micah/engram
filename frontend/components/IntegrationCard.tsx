"use client"

import { useState } from "react"
import { motion } from "framer-motion"
import { Play, Loader2, Plug, Unplug } from "lucide-react"
import { StatusBadge } from "@/components/StatusBadge"
import { getIntegrationMeta } from "@/lib/integrationIcons"
import type { IntegrationInfo } from "@/lib/api"

interface IntegrationCardProps {
  integration: IntegrationInfo
  index?: number
  onConnect: () => void
  onDisconnect: () => void | Promise<void>
  onToggle: () => void | Promise<void>
  onTest: () => void | Promise<void>
}

export function IntegrationCard({
  integration,
  index = 0,
  onConnect,
  onDisconnect,
  onToggle,
  onTest,
}: IntegrationCardProps) {
  const { name, display_name, status, enabled, mock_mode, connected, via_env } = integration
  const [isToggling, setIsToggling] = useState(false)
  const [testing, setTesting] = useState(false)
  const [disconnecting, setDisconnecting] = useState(false)
  const { icon: Icon, color } = getIntegrationMeta(name)

  // A source is usable once the user has connected it or it's set via env.
  const active = connected || via_env

  const wrap = (fn: () => void | Promise<void>, set: (b: boolean) => void) => async () => {
    set(true)
    try {
      await fn()
    } finally {
      set(false)
    }
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 18 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, delay: Math.min(index * 0.04, 0.4), ease: [0.22, 1, 0.36, 1] }}
      whileHover={{ y: -3 }}
      className="group relative flex flex-col overflow-hidden rounded-2xl glass p-5 transition-shadow duration-300 hover:shadow-glow"
    >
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
            <h3 className="text-[15px] font-semibold leading-tight">{display_name}</h3>
            <p className="text-xs text-muted-foreground">{name}</p>
          </div>
        </div>
        <StatusBadge status={status} mockMode={mock_mode} />
      </div>

      <div className="relative mt-6 flex items-center justify-between gap-2">
        {active ? (
          <>
            <button
              type="button"
              role="switch"
              aria-checked={enabled}
              onClick={wrap(onToggle, setIsToggling)}
              disabled={isToggling}
              className="flex items-center gap-2.5"
            >
              <span
                className={`relative inline-flex h-5 w-9 shrink-0 items-center rounded-full transition-colors ${
                  enabled ? "bg-gradient-to-r from-brand-violet to-brand-indigo" : "bg-white/10"
                }`}
              >
                <span
                  className={`ml-0.5 grid h-4 w-4 place-items-center rounded-full bg-white shadow transition-transform ${
                    enabled ? "translate-x-4" : "translate-x-0"
                  }`}
                >
                  {isToggling && <Loader2 className="h-2.5 w-2.5 animate-spin text-brand-violet" />}
                </span>
              </span>
              <span className="text-sm text-muted-foreground">
                {enabled ? "Enabled" : "Disabled"}
              </span>
            </button>

            <div className="flex items-center gap-1.5">
              <button
                onClick={wrap(onTest, setTesting)}
                disabled={testing}
                className="flex items-center gap-1.5 rounded-lg border border-white/10 bg-white/[0.03] px-2.5 py-1.5 text-xs font-medium transition-colors hover:border-brand-violet/50 hover:text-white disabled:opacity-40"
              >
                {testing ? <Loader2 className="h-3 w-3 animate-spin" /> : <Play className="h-3 w-3" />}
                Test
              </button>
              {connected && (
                <button
                  onClick={wrap(onDisconnect, setDisconnecting)}
                  disabled={disconnecting}
                  title="Disconnect"
                  className="flex items-center gap-1.5 rounded-lg border border-white/10 bg-white/[0.03] px-2.5 py-1.5 text-xs font-medium text-muted-foreground transition-colors hover:border-red-500/50 hover:text-red-300 disabled:opacity-40"
                >
                  {disconnecting ? <Loader2 className="h-3 w-3 animate-spin" /> : <Unplug className="h-3 w-3" />}
                </button>
              )}
            </div>
          </>
        ) : (
          <button
            onClick={onConnect}
            className="flex w-full items-center justify-center gap-1.5 rounded-lg bg-gradient-to-r from-brand-violet to-brand-indigo px-3 py-2 text-sm font-semibold text-white shadow-glow transition-opacity hover:opacity-90"
          >
            <Plug className="h-4 w-4" />
            Connect
          </button>
        )}
      </div>

      {via_env && !connected && (
        <p className="relative mt-2 text-[11px] text-muted-foreground">Configured via server env</p>
      )}
    </motion.div>
  )
}
