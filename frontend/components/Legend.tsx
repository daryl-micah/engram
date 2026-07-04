"use client"

const ITEMS: { type: string; color: string; label: string }[] = [
  { type: "Decision", color: "#ff8c00", label: "Decision" },
  { type: "Bug", color: "#e63946", label: "Bug" },
  { type: "Fix", color: "#2ecc71", label: "Fix" },
  { type: "Feature", color: "#3498db", label: "Feature" },
  { type: "Person", color: "#cccccc", label: "Person" },
  { type: "Convention", color: "#9b59b6", label: "Convention" },
]

export default function Legend() {
  return (
    <div className="absolute bottom-20 left-4 bg-[#1a1d27]/90 border border-[#2a2d3a] rounded-lg p-3 text-xs space-y-1.5 z-10">
      {ITEMS.map((item) => (
        <div key={item.type} className="flex items-center gap-2">
          <span
            className="w-2.5 h-2.5 rounded-full"
            style={{ backgroundColor: item.color }}
          />
          <span className="text-[#8b949e]">{item.label}</span>
        </div>
      ))}
    </div>
  )
}
