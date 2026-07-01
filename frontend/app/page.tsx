"use client"

import { useState, useEffect, useCallback } from "react"
import ForceGraph from "@/components/ForceGraph"
import AskBar from "@/components/AskBar"
import NodePanel from "@/components/NodePanel"
import TimelineSlider from "@/components/TimelineSlider"
import { fetchGraph, queryMemories, triggerIngest, triggerSurface } from "@/lib/api"
import type { EngramNode, GraphData, QueryResult } from "@/lib/api"

export default function Home() {
  const [graph, setGraph] = useState<GraphData>({ nodes: [], edges: [] })
  const [selectedNode, setSelectedNode] = useState<EngramNode | null>(null)
  const [highlightIds, setHighlightIds] = useState<Set<string>>(new Set())
  const [queryResult, setQueryResult] = useState<QueryResult | null>(null)
  const [queryLoading, setQueryLoading] = useState(false)
  const [timeline, setTimeline] = useState(1)
  const [ingesting, setIngesting] = useState(false)

  const loadGraph = useCallback(async () => {
    try {
      const data = await fetchGraph()
      setGraph(data)
    } catch { }
  }, [])

  useEffect(() => { loadGraph() }, [loadGraph])

  const handleAsk = async (question: string) => {
    setQueryLoading(true)
    setQueryResult(null)
    try {
      const result = await queryMemories(question)
      setQueryResult(result)
      setHighlightIds(new Set(result.source_nodes.map((n) => n.id)))
    } catch { }
    setQueryLoading(false)
  }

  const handleIngest = async () => {
    setIngesting(true)
    await triggerIngest()
    await triggerSurface()
    await loadGraph()
    setIngesting(false)
  }

  return (
    <div className="h-screen flex flex-col bg-[#0f1117]">
      <header className="flex items-center justify-between px-6 py-3 border-b border-[#2a2d3a]">
        <h1 className="text-lg font-bold tracking-tight">
          <span className="text-[#6c63ff]">E</span>ngram
        </h1>
        <AskBar onAsk={handleAsk} loading={queryLoading} />
        <button
          onClick={handleIngest}
          disabled={ingesting}
          className="text-xs bg-[#1a1d27] border border-[#2a2d3a] hover:border-[#6c63ff] px-3 py-1.5 rounded transition-colors"
        >
          {ingesting ? "Ingesting..." : "Harvest"}
        </button>
      </header>

      <main className="flex-1 flex overflow-hidden">
        <div className="flex-1 relative">
          <ForceGraph
            nodes={graph.nodes}
            edges={graph.edges}
            highlightIds={highlightIds}
            onNodeClick={setSelectedNode}
          />
          {queryResult && (
            <div className="absolute bottom-4 left-4 right-4 bg-[#1a1d27] border border-[#2a2d3a] rounded-lg p-4 max-w-lg">
              <p className="text-sm text-[#8b949e] mb-1">Answer</p>
              <p className="text-sm whitespace-pre-wrap">{queryResult.answer}</p>
            </div>
          )}
        </div>
        <NodePanel node={selectedNode} onClose={() => { setSelectedNode(null); setHighlightIds(new Set()) }} />
      </main>

      <TimelineSlider min={1} max={30} value={timeline} onChange={setTimeline} />
    </div>
  )
}
