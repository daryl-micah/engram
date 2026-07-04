"use client"

import { Clock } from "lucide-react"

interface Props {
  min: number
  max: number
  value: number
  onChange: (v: number) => void
  earliestDate?: string
  count?: number
}

export default function TimelineSlider({ min, max, value, onChange, earliestDate, count }: Props) {
  const pct = max > 0 ? Math.round((value / max) * 100) : 100

  return (
    <div className="flex items-center gap-3 border-t border-white/5 bg-black/20 px-4 py-2.5">
      <span className="flex items-center gap-1.5 whitespace-nowrap text-[11px] font-medium text-muted-foreground">
        <Clock className="h-3.5 w-3.5" /> Timeline
      </span>
      {earliestDate && (
        <span className="hidden whitespace-nowrap text-[11px] text-muted-foreground/70 sm:inline">
          {earliestDate}
        </span>
      )}
      <div className="relative flex-1">
        <div className="pointer-events-none absolute top-1/2 h-1.5 w-full -translate-y-1/2 rounded-full bg-white/8" />
        <div
          className="pointer-events-none absolute top-1/2 h-1.5 -translate-y-1/2 rounded-full bg-gradient-to-r from-brand-violet to-brand-cyan"
          style={{ width: `${pct}%` }}
        />
        <input
          type="range"
          min={min}
          max={max}
          value={value}
          onChange={(e) => onChange(Number(e.target.value))}
          className="relative h-4 w-full cursor-pointer appearance-none bg-transparent outline-none
            [&::-webkit-slider-thumb]:h-3.5 [&::-webkit-slider-thumb]:w-3.5 [&::-webkit-slider-thumb]:appearance-none
            [&::-webkit-slider-thumb]:rounded-full [&::-webkit-slider-thumb]:border-2 [&::-webkit-slider-thumb]:border-white
            [&::-webkit-slider-thumb]:bg-brand-violet [&::-webkit-slider-thumb]:shadow-[0_0_10px_2px_rgba(124,108,255,0.6)]
            [&::-webkit-slider-thumb]:transition-transform [&::-webkit-slider-thumb]:hover:scale-125
            [&::-moz-range-thumb]:h-3.5 [&::-moz-range-thumb]:w-3.5 [&::-moz-range-thumb]:rounded-full
            [&::-moz-range-thumb]:border-2 [&::-moz-range-thumb]:border-white [&::-moz-range-thumb]:bg-brand-violet"
        />
      </div>
      <span className="w-24 whitespace-nowrap text-right text-[11px] font-medium tabular-nums text-muted-foreground">
        {count != null ? `${count} shown` : `${pct}%`}
      </span>
    </div>
  )
}
