"use client"

import { useState, FormEvent } from "react"
import { motion } from "framer-motion"
import { Search } from "lucide-react"

interface Props {
  onAsk: (question: string) => void
  loading: boolean
}

export default function AskBar({ onAsk, loading }: Props) {
  const [value, setValue] = useState("")

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault()
    if (value.trim()) onAsk(value.trim())
  }

  return (
    <form onSubmit={handleSubmit} className="flex items-center gap-2 w-full max-w-2xl">
      <div className="flex-1 relative">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-[#484c5a] w-4 h-4" />
        <input
          className="w-full bg-[#1a1d27] border border-[#2a2d3a] rounded-lg py-2.5 pl-10 pr-4 text-sm text-[#e1e4e8] placeholder-[#484c5a] outline-none focus:border-[#6c63ff] focus:ring-2 focus:ring-[#6c63ff]/20 transition-all"
          placeholder="Ask Anything about your project's memory..."
          value={value}
          onChange={(e) => setValue(e.target.value)}
        />
      </div>
      <motion.button
        whileTap={{ scale: 0.95 }}
        whileHover={{ scale: 1.02 }}
        type="submit"
        disabled={loading || !value.trim()}
        className="bg-[#6c63ff] hover:bg-[#5a52e0] disabled:opacity-40 px-4 py-2.5 rounded-lg text-sm font-medium transition-colors"
      >
        {loading ? "Searching..." : "Ask"}
      </motion.button>
    </form>
  )
}
