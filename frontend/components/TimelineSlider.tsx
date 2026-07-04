"use client"

interface Props {
  min: number
  max: number
  value: number
  onChange: (v: number) => void
  earliestDate?: string
}

export default function TimelineSlider({ min, max, value, onChange, earliestDate }: Props) {
  const pct = max > 0 ? Math.round((value / max) * 100) : 0

  return (
    <div className="flex items-center gap-3 px-4 py-2 bg-[#1a1d27] border-t border-[#2a2d3a]">
      <span className="text-xs text-[#484c5a] whitespace-nowrap">Memory Timeline</span>
      <input
        type="range"
        min={min}
        max={max}
        value={value}
        onChange={(e) => onChange(Number(e.target.value))}
        className="flex-1 h-1 appearance-none bg-[#2a2d3a] rounded-full outline-none
          [&::-webkit-slider-thumb]:appearance-none [&::-webkit-slider-thumb]:w-3 [&::-webkit-slider-thumb]:h-3
          [&::-webkit-slider-thumb]:rounded-full [&::-webkit-slider-thumb]:bg-[#6c63ff] [&::-webkit-slider-thumb]:cursor-pointer"
      />
      <span className="text-xs text-[#8b949e] w-20 text-right font-mono">
        {pct}%
      </span>
    </div>
  )
}
