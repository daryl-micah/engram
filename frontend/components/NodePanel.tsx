"use client"

import { motion, AnimatePresence } from "framer-motion"
import { X, ExternalLink } from "lucide-react"
import type { EngramNode } from "@/lib/api"

const BADGE_COLORS: Record<string, string> = {
  Decision: "bg-orange-500/20 text-orange-400",
  Bug: "bg-red-500/20 text-red-400",
  Fix: "bg-green-500/20 text-green-400",
  Feature: "bg-blue-500/20 text-blue-400",
  Person: "bg-gray-500/20 text-gray-400",
  Convention: "bg-purple-500/20 text-purple-400",
}

interface Props {
  node: EngramNode | null
  onClose: () => void
}

export default function NodePanel({ node, onClose }: Props) {
  if (!node) return null

  return (
    <AnimatePresence mode="wait">
      <motion.div
        key={node.id}
        initial={{ x: 300, opacity: 0 }}
        animate={{ x: 0, opacity: 1 }}
        exit={{ x: 300, opacity: 0 }}
        transition={{ type: "spring", damping: 25, stiffness: 300 }}
        className="w-full md:w-96 bg-[#1a1d27] border-l border-[#2a2d3a] p-5 overflow-y-auto"
      >
        <div className="flex items-center justify-between mb-4">
          <span className={`text-xs font-medium px-2 py-0.5 rounded-full ${BADGE_COLORS[node.type] || ""}`}>
            {node.type}
          </span>
          <button onClick={onClose} className="text-[#484c5a] hover:text-[#e1e4e8] transition-colors">
            <X className="w-4 h-4" />
          </button>
        </div>

        <h2 className="text-base font-semibold mb-2">{node.label}</h2>
        <p className="text-sm text-[#8b949e] mb-4">{node.summary}</p>

        <div className="space-y-3 text-sm">
          <div>
            <span className="text-[#484c5a] text-xs uppercase tracking-wide">Source</span>
            <p className="capitalize">{node.source}</p>
          </div>

          <div>
            <span className="text-[#484c5a] text-xs uppercase tracking-wide">Tags</span>
            <div className="flex flex-wrap gap-1 mt-1">
              {node.tags.map((t) => (
                <span key={t} className="bg-[#0f1117] text-[#8b949e] px-2 py-0.5 rounded text-xs">
                  {t}
                </span>
              ))}
            </div>
          </div>

          {node.source_url && (
            <a
              href={node.source_url}
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-1 text-[#6c63ff] hover:underline"
            >
              <ExternalLink className="w-3 h-3" /> Open source
            </a>
          )}
        </div>
      </motion.div>
    </AnimatePresence>
  )
}
