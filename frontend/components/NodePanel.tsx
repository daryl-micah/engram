"use client"

import { motion } from "framer-motion"
import { X, ExternalLink, Tag, Database, Clock } from "lucide-react"
import type { EngramNode } from "@/lib/api"
import { TYPE_COLORS } from "@/components/ForceGraph"
import { safeHttpUrl } from "@/lib/utils"

interface Props {
  node: EngramNode
  onClose: () => void
  mobile?: boolean
}

export default function NodePanel({ node, onClose, mobile }: Props) {
  const color = TYPE_COLORS[node.type] || "#8b8fa8"
  const sourceUrl = safeHttpUrl(node.source_url)

  return (
    <motion.div
      key={node.id}
      initial={mobile ? { y: 320, opacity: 0 } : { x: 340, opacity: 0 }}
      animate={mobile ? { y: 0, opacity: 1 } : { x: 0, opacity: 1 }}
      exit={mobile ? { y: 320, opacity: 0 } : { x: 340, opacity: 0 }}
      transition={{ type: "spring", damping: 28, stiffness: 320 }}
      className={`glass-strong w-full overflow-y-auto border-l border-white/5 p-5 md:w-96 ${
        mobile ? "rounded-t-2xl" : "h-full"
      }`}
    >
      {/* type accent bar */}
      <div
        className="mb-4 h-1 w-full rounded-full"
        style={{ background: `linear-gradient(90deg, ${color}, transparent)` }}
      />

      <div className="mb-4 flex items-start justify-between gap-3">
        <span
          className="inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-semibold"
          style={{ background: `${color}22`, color }}
        >
          <span className="h-1.5 w-1.5 rounded-full" style={{ background: color }} />
          {node.type}
        </span>
        <button
          onClick={onClose}
          className="grid h-7 w-7 place-items-center rounded-lg border border-white/10 bg-white/[0.03] text-muted-foreground transition-colors hover:text-foreground"
        >
          <X className="h-4 w-4" />
        </button>
      </div>

      <h2 className="text-lg font-semibold leading-snug tracking-tight">{node.label}</h2>
      {node.summary && (
        <p className="mt-2 text-sm leading-relaxed text-muted-foreground">{node.summary}</p>
      )}

      <div className="mt-5 space-y-4">
        <div className="flex items-center gap-2.5 rounded-lg border border-white/5 bg-white/[0.02] px-3 py-2.5">
          <Database className="h-4 w-4 text-brand-violet" />
          <div>
            <p className="text-[10px] uppercase tracking-wide text-muted-foreground">Source</p>
            <p className="text-sm capitalize">{node.source || "—"}</p>
          </div>
        </div>

        {node.created_at && (
          <div className="flex items-center gap-2.5 rounded-lg border border-white/5 bg-white/[0.02] px-3 py-2.5">
            <Clock className="h-4 w-4 text-brand-cyan" />
            <div>
              <p className="text-[10px] uppercase tracking-wide text-muted-foreground">Created</p>
              <p className="text-sm">{new Date(node.created_at).toLocaleString()}</p>
            </div>
          </div>
        )}

        {node.tags?.length > 0 && (
          <div>
            <p className="mb-2 flex items-center gap-1.5 text-[10px] uppercase tracking-wide text-muted-foreground">
              <Tag className="h-3 w-3" /> Tags
            </p>
            <div className="flex flex-wrap gap-1.5">
              {node.tags.map((t) => (
                <span
                  key={t}
                  className="rounded-md border border-white/10 bg-white/[0.03] px-2 py-0.5 text-xs text-foreground/80"
                >
                  {t}
                </span>
              ))}
            </div>
          </div>
        )}

        {sourceUrl && (
          <a
            href={sourceUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="flex items-center justify-center gap-1.5 rounded-lg border border-brand-violet/30 bg-brand-violet/10 px-3 py-2.5 text-sm font-medium text-brand-violet transition-colors hover:bg-brand-violet/20"
          >
            <ExternalLink className="h-4 w-4" /> Open source
          </a>
        )}
      </div>
    </motion.div>
  )
}
