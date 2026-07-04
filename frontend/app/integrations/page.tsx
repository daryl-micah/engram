"use client"

import { useState, useEffect, useMemo } from "react"
import { motion } from "framer-motion"
import { Plug, CheckCircle2, FlaskConical } from "lucide-react"
import { IntegrationCard } from "@/components/IntegrationCard"
import { IntegrationTestModal } from "@/components/IntegrationTestModal"
import { getIntegrations, toggleIntegration, testIntegration } from "@/lib/api"
import type { IntegrationInfo, IntegrationTestResponse } from "@/lib/api"
import { toast } from "sonner"
import { useAuth, useClerk } from "@clerk/nextjs"

export default function IntegrationsPage() {
  const [integrations, setIntegrations] = useState<IntegrationInfo[]>([])
  const [loading, setLoading] = useState(true)
  const [testResult, setTestResult] = useState<IntegrationTestResponse | null>(null)
  const [showTestModal, setShowTestModal] = useState(false)

  const { isSignedIn } = useAuth()
  const clerk = useClerk()

  const requireSignIn = () => {
    if (isSignedIn) return true
    toast.info("Sign in to manage integrations")
    clerk.openSignIn()
    return false
  }

  useEffect(() => {
    loadIntegrations()
  }, [])

  const loadIntegrations = async () => {
    try {
      setLoading(true)
      const data = await getIntegrations()
      setIntegrations(data.integrations)
    } catch (error) {
      toast.error("Failed to load integrations")
      console.error(error)
    } finally {
      setLoading(false)
    }
  }

  const handleToggle = async (name: string) => {
    if (!requireSignIn()) return
    try {
      const result = await toggleIntegration(name)
      setIntegrations((prev) =>
        prev.map((int) => (int.name === name ? { ...int, enabled: result.enabled } : int))
      )
      toast.success(result.enabled ? `${name} enabled` : `${name} disabled`)
    } catch (error) {
      toast.error(`Failed to toggle ${name}`)
      console.error(error)
    }
  }

  const handleTest = async (name: string) => {
    if (!requireSignIn()) return
    try {
      const result = await testIntegration(name)
      setTestResult(result)
      setShowTestModal(true)
      if (result.success) toast.success(`${name} connection successful`)
      else toast.error(`${name} connection failed`)
    } catch (error) {
      toast.error(`Failed to test ${name}`)
      console.error(error)
    }
  }

  const stats = useMemo(() => {
    const configured = integrations.filter((i) => i.status === "configured").length
    const enabled = integrations.filter((i) => i.enabled).length
    return { total: integrations.length, configured, enabled }
  }, [integrations])

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, ease: [0.22, 1, 0.36, 1] }}
      className="mx-auto max-w-screen-2xl"
    >
      {/* Hero header */}
      <div className="relative mb-8 overflow-hidden rounded-2xl glass-strong p-6 sm:p-8">
        <div className="pointer-events-none absolute -right-10 -top-10 h-40 w-40 rounded-full bg-brand-violet/25 blur-3xl" />
        <div className="pointer-events-none absolute -bottom-16 left-20 h-40 w-40 rounded-full bg-brand-cyan/15 blur-3xl" />
        <div className="relative flex flex-col gap-5 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <span className="inline-flex items-center gap-1.5 rounded-full border border-white/10 bg-white/[0.03] px-2.5 py-1 text-[11px] font-medium text-brand-violet">
              <Plug className="h-3 w-3" /> Data sources
            </span>
            <h1 className="mt-3 text-3xl font-bold tracking-tight">
              <span className="text-gradient">Integrations</span>
            </h1>
            <p className="mt-1 max-w-md text-sm text-muted-foreground">
              Connect the tools your team already uses. Engram harvests, connects, and remembers
              everything that matters.
            </p>
          </div>

          <div className="flex gap-3">
            <StatChip icon={Plug} label="Sources" value={stats.total} />
            <StatChip icon={CheckCircle2} label="Configured" value={stats.configured} accent />
            <StatChip icon={FlaskConical} label="Enabled" value={stats.enabled} />
          </div>
        </div>
      </div>

      {loading ? (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
          {Array.from({ length: 6 }).map((_, i) => (
            <div
              key={i}
              className="h-[152px] animate-pulse rounded-2xl border border-white/5 bg-white/[0.02]"
            />
          ))}
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
          {integrations.map((integration, i) => (
            <IntegrationCard
              key={integration.name}
              name={integration.name}
              displayName={integration.display_name}
              status={integration.status}
              enabled={integration.enabled}
              mockMode={integration.mock_mode}
              index={i}
              onToggle={() => handleToggle(integration.name)}
              onTest={() => handleTest(integration.name)}
            />
          ))}
        </div>
      )}

      {testResult && (
        <IntegrationTestModal
          open={showTestModal}
          onClose={() => setShowTestModal(false)}
          integrationName={testResult.name}
          success={testResult.success}
          message={testResult.message}
        />
      )}
    </motion.div>
  )
}

function StatChip({
  icon: Icon,
  label,
  value,
  accent,
}: {
  icon: React.ComponentType<{ className?: string }>
  label: string
  value: number
  accent?: boolean
}) {
  return (
    <div className="flex min-w-[84px] flex-col gap-1 rounded-xl border border-white/10 bg-white/[0.03] px-3.5 py-2.5">
      <span className="flex items-center gap-1.5 text-[11px] text-muted-foreground">
        <Icon className={`h-3.5 w-3.5 ${accent ? "text-emerald-400" : "text-brand-violet"}`} />
        {label}
      </span>
      <span className="text-2xl font-bold tabular-nums leading-none">{value}</span>
    </div>
  )
}
