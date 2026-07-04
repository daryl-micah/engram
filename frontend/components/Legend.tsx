"use client"

import { useState } from "react"
import { motion, AnimatePresence } from "framer-motion"
import { ChevronDown } from "lucide-react"
import { TYPE_COLORS } from "@/components/ForceGraph"

export default function Legend() {
  const [open, setOpen] = useState(true)
  const items = Object.entries(TYPE_COLORS)

  return (
    <div className="absolute bottom-4 left-4 z-10 overflow-hidden rounded-xl glass text-xs">
      <button
        onClick={() => setOpen((o) => !o)
        }
        className="flex w-full items-center justify-between gap-6 px-3 py-2 font-medium"
      >
        <span className="text-muted-foreground">Memory types</span>
        <ChevronDown className={`h-3.5 w-3.5 text-muted-foreground transition-transform ${open ? "" : "-rotate-90"}`} />
      </button>
      <AnimatePresence initial={false}>
        {open && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: "auto", opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.2 }}
            className="space-y-1.5 px-3 pb-2.5"
          >
            {items.map(([type, color]) => (
              <div key={type} className="flex items-center gap-2">
                <span
                  className="h-2.5 w-2.5 rounded-full"
                  style={{ background: color, boxShadow: `0 0 8px ${color}` }}
                />
                <span className="text-foreground/80">{type}</span>
              </div>
            ))}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
