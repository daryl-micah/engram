"use client"

import { useState, useEffect, FormEvent } from "react"
import { motion, AnimatePresence } from "framer-motion"
import { X, ExternalLink, Loader2, ShieldCheck } from "lucide-react"
import { connectIntegration } from "@/lib/api"
import { getIntegrationMeta } from "@/lib/integrationIcons"
import type { IntegrationInfo } from "@/lib/api"
import { toast } from "sonner"

interface Props {
  integration: IntegrationInfo | null
  onClose: () => void
  onConnected: (name: string) => void
}

export function ConnectIntegrationModal({ integration, onClose, onConnected }: Props) {
  const [values, setValues] = useState<Record<string, string>>({})
  const [submitting, setSubmitting] = useState(false)

  useEffect(() => {
    setValues({})
  }, [integration?.name])

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && onClose()
    window.addEventListener("keydown", onKey)
    return () => window.removeEventListener("keydown", onKey)
  }, [onClose])

  if (!integration) return null
  const { icon: Icon, color } = getIntegrationMeta(integration.name)

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    const missing = integration.fields.filter(
      (f) => f.required && !(values[f.key] || "").trim()
    )
    if (missing.length) {
      toast.error(`Fill in: ${missing.map((f) => f.label).join(", ")}`)
      return
    }
    setSubmitting(true)
    try {
      await connectIntegration(integration.name, values)
      toast.success(`${integration.display_name} connected`)
      onConnected(integration.name)
      onClose()
    } catch (err) {
      toast.error((err as Error)?.message || "Failed to connect")
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <AnimatePresence>
      {integration && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          className="fixed inset-0 z-[60] flex items-center justify-center bg-black/60 p-4 backdrop-blur-sm"
          onClick={onClose}
        >
          <motion.div
            initial={{ opacity: 0, y: 20, scale: 0.97 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 12, scale: 0.97 }}
            transition={{ type: "spring", stiffness: 320, damping: 28 }}
            onClick={(e) => e.stopPropagation()}
            className="w-full max-w-md overflow-hidden rounded-2xl glass-strong shadow-glow"
          >
            {/* header */}
            <div className="flex items-start justify-between gap-3 border-b border-white/5 p-5">
              <div className="flex items-center gap-3">
                <div
                  className="grid h-11 w-11 place-items-center rounded-xl ring-1 ring-inset ring-white/10"
                  style={{ background: `linear-gradient(140deg, ${color}33, ${color}12)` }}
                >
                  <Icon className="h-5 w-5" style={{ color }} />
                </div>
                <div>
                  <h2 className="text-base font-semibold leading-tight">
                    Connect {integration.display_name}
                  </h2>
                  <p className="text-xs text-muted-foreground">
                    Credentials are encrypted and stored per account.
                  </p>
                </div>
              </div>
              <button
                onClick={onClose}
                className="grid h-7 w-7 place-items-center rounded-lg border border-white/10 bg-white/[0.03] text-muted-foreground transition-colors hover:text-foreground"
              >
                <X className="h-4 w-4" />
              </button>
            </div>

            <form onSubmit={handleSubmit} className="space-y-4 p-5">
              {integration.fields.map((f) => (
                <div key={f.key}>
                  <label className="mb-1.5 flex items-center gap-1.5 text-xs font-medium text-foreground/90">
                    {f.label}
                    {!f.required && (
                      <span className="text-[10px] font-normal text-muted-foreground">
                        (optional)
                      </span>
                    )}
                  </label>
                  <input
                    type={f.type === "password" ? "password" : "text"}
                    autoComplete="off"
                    spellCheck={false}
                    placeholder={f.placeholder}
                    value={values[f.key] ?? ""}
                    onChange={(e) => setValues((v) => ({ ...v, [f.key]: e.target.value }))}
                    className="w-full rounded-lg border border-white/10 bg-black/30 px-3 py-2 text-sm outline-none transition-colors placeholder:text-muted-foreground/60 focus:border-brand-violet/60"
                  />
                  {f.help && (
                    <p className="mt-1 text-[11px] text-muted-foreground">{f.help}</p>
                  )}
                </div>
              ))}

              <div className="flex items-center gap-1.5 rounded-lg border border-white/5 bg-white/[0.02] px-3 py-2 text-[11px] text-muted-foreground">
                <ShieldCheck className="h-3.5 w-3.5 text-emerald-400" />
                Encrypted at rest. Never shown again after saving.
              </div>

              <div className="flex items-center justify-between gap-3 pt-1">
                {integration.docs_url ? (
                  <a
                    href={integration.docs_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="flex items-center gap-1 text-xs text-brand-violet hover:underline"
                  >
                    <ExternalLink className="h-3 w-3" /> Where do I find this?
                  </a>
                ) : (
                  <span />
                )}
                <button
                  type="submit"
                  disabled={submitting}
                  className="flex items-center gap-1.5 rounded-lg bg-gradient-to-r from-brand-violet to-brand-indigo px-4 py-2 text-sm font-semibold text-white shadow-glow transition-opacity hover:opacity-90 disabled:opacity-50"
                >
                  {submitting && <Loader2 className="h-3.5 w-3.5 animate-spin" />}
                  {submitting ? "Connecting…" : "Connect"}
                </button>
              </div>
            </form>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  )
}
