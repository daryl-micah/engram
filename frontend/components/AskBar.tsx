"use client"

import { useState, FormEvent } from "react"
import { motion } from "framer-motion"
import { Search, CornerDownLeft, Loader2 } from "lucide-react"

interface Props {
  onAsk: (question: string) => void
  loading: boolean
}

export default function AskBar({ onAsk, loading }: Props) {
  const [value, setValue] = useState("")
  const [focused, setFocused] = useState(false)

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault()
    if (value.trim() && !loading) onAsk(value.trim())
  }

  return (
    <form onSubmit={handleSubmit} className="relative mx-auto flex w-full max-w-2xl items-center gap-2">
      <div className="relative flex-1">
        {/* animated focus glow */}
        <motion.div
          aria-hidden
          animate={{ opacity: focused ? 1 : 0 }}
          transition={{ duration: 0.25 }}
          className="pointer-events-none absolute -inset-px rounded-xl bg-gradient-to-r from-brand-violet/40 via-brand-indigo/30 to-brand-cyan/40 blur-[6px]"
        />
        <div className="relative flex items-center">
          {loading ? (
            <Loader2 className="absolute left-3.5 h-4 w-4 animate-spin text-brand-violet" />
          ) : (
            <Search className="absolute left-3.5 h-4 w-4 text-muted-foreground" />
          )}
          <input
            className="w-full rounded-xl border border-white/10 bg-black/30 py-2.5 pl-10 pr-16 text-sm text-foreground outline-none transition-colors placeholder:text-muted-foreground focus:border-brand-violet/60"
            placeholder="Ask anything about your project's memory…"
            value={value}
            onChange={(e) => setValue(e.target.value)}
            onFocus={() => setFocused(true)}
            onBlur={() => setFocused(false)}
          />
          <kbd className="pointer-events-none absolute right-3 hidden items-center gap-1 rounded border border-white/10 bg-white/[0.04] px-1.5 py-0.5 text-[10px] text-muted-foreground sm:flex">
            <CornerDownLeft className="h-3 w-3" />
          </kbd>
        </div>
      </div>
      <motion.button
        whileTap={{ scale: 0.96 }}
        whileHover={{ scale: 1.03 }}
        type="submit"
        disabled={loading || !value.trim()}
        className="rounded-xl bg-gradient-to-r from-brand-violet to-brand-indigo px-4 py-2.5 text-sm font-semibold text-white shadow-glow transition-opacity hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-40"
      >
        {loading ? "Thinking…" : "Ask"}
      </motion.button>
    </form>
  )
}
