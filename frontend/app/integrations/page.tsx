"use client"

import { useState, useEffect } from "react"
import { motion } from "framer-motion"
import { IntegrationCard } from "@/components/IntegrationCard"
import { IntegrationTestModal } from "@/components/IntegrationTestModal"
import { Skeleton } from "@/components/ui/skeleton"
import { getIntegrations, toggleIntegration, testIntegration } from "@/lib/api"
import type { IntegrationInfo, IntegrationTestResponse } from "@/lib/api"
import { toast } from "sonner"

export default function IntegrationsPage() {
  const [integrations, setIntegrations] = useState<IntegrationInfo[]>([])
  const [loading, setLoading] = useState(true)
  const [testResult, setTestResult] = useState<IntegrationTestResponse | null>(null)
  const [showTestModal, setShowTestModal] = useState(false)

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
    try {
      const result = await toggleIntegration(name)
      
      // Update local state
      setIntegrations(prev =>
        prev.map(int =>
          int.name === name ? { ...int, enabled: result.enabled } : int
        )
      )
      
      toast.success(
        result.enabled
          ? `${name} integration enabled`
          : `${name} integration disabled`
      )
    } catch (error) {
      toast.error(`Failed to toggle ${name}`)
      console.error(error)
    }
  }

  const handleTest = async (name: string) => {
    try {
      const result = await testIntegration(name)
      setTestResult(result)
      setShowTestModal(true)
      
      if (result.success) {
        toast.success(`${name} connection successful`)
      } else {
        toast.error(`${name} connection failed`)
      }
    } catch (error) {
      toast.error(`Failed to test ${name}`)
      console.error(error)
    }
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="h-[calc(100vh-6rem)] bg-[#0f1117] rounded-lg border border-[#2a2d3a] overflow-auto"
    >
      <div className="p-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2">Integrations</h1>
          <p className="text-muted-foreground">
            Manage your data sources and connections
          </p>
        </div>

        {loading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {Array.from({ length: 6 }).map((_, i) => (
              <Skeleton key={i} className="h-40 w-full" />
            ))}
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {integrations.map((integration) => (
              <IntegrationCard
                key={integration.name}
                name={integration.name}
                displayName={integration.display_name}
                status={integration.status}
                enabled={integration.enabled}
                mockMode={integration.mock_mode}
                onToggle={() => handleToggle(integration.name)}
                onTest={() => handleTest(integration.name)}
              />
            ))}
          </div>
        )}
      </div>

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
