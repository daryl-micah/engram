"use client"

import { useState, useEffect, useCallback, useMemo } from "react"
import { motion } from "framer-motion"
import ForceGraph from "@/components/ForceGraph"
import AskBar from "@/components/AskBar"
import NodePanel from "@/components/NodePanel"
import TimelineSlider from "@/components/TimelineSlider"
import Toast from "@/components/Toast"
import Legend from "@/components/Legend"
import { fetchGraph, queryMemories, triggerIngest, triggerSurface } from "@/lib/api"
import type { EngramNode, GraphData, QueryResult } from "@/lib/api"

export default function Home() {
  const [allGraphData, setAllGraphData] = useState<GraphData>({ nodes: [], edges: [] })
  const [selectedNode, setSelectedNode] = useState<EngramNode | null>(null)
  const [highlightIds, setHighlightIds] = useState<Set<string>>(new Set())
  const [queryResult, setQueryResult] = useState<QueryResult | null>(null)
  const [queryLoading, setQueryLoading] = useState(false)
  const [timeline, setTimeline] = useState(100)
  const [ingesting, setIngesting] = useState(false)
  const [graphLoading, setGraphLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const loadGraph = useCallback(async () => {
    setGraphLoading(true)
    try {
      const data = await fetchGraph()
      setAllGraphData(data)
    } catch {
      setError("Failed to load graph data")
    }
    setGraphLoading(false)
  }, [])

  useEffect(() => { loadGraph() }, [loadGraph])

  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        setSelectedNode(null)
        setHighlightIds(new Set())
        setQueryResult(null)
      }
    }
    window.addEventListener("keydown", handler)
    return () => window.removeEventListener("keydown", handler)
  }, [])

  const { timelineMin, timelineMax, earliestDate } = useMemo(() => {
    const timestamps = allGraphData.nodes
      .map(n => n.created_at ? new Date(n.created_at).getTime() : 0)
      .filter(t => t > 0)
    if (timestamps.length === 0) return { timelineMin: 0, timelineMax: 0, earliestDate: "" }
    const min = Math.min(...timestamps)
    const max = Math.max(...timestamps)
    return {
      timelineMin: 0,
      timelineMax: Math.max(1, Math.ceil((max - min) / (1000 * 60 * 60 * 24))),
      earliestDate: new Date(min).toLocaleDateString(),
    }
  }, [allGraphData])

  const filteredGraph = useMemo(() => {
    if (allGraphData.nodes.length === 0 || timelineMax === 0) return allGraphData

    const timestamps = allGraphData.nodes
      .map(n => n.created_at ? new Date(n.created_at).getTime() : 0)
      .filter(t => t > 0)
    const minDate = Math.min(...timestamps)
    const cutoffMs = minDate + timeline * (1000 * 60 * 60 * 24)
    const cutoff = new Date(cutoffMs)

    const visibleIds = new Set(
      allGraphData.nodes
        .filter(n => n.created_at && new Date(n.created_at).getTime() <= cutoff.getTime())
        .map(n => n.id)
    )
    return {
      nodes: allGraphData.nodes.filter(n => visibleIds.has(n.id)),
      edges: allGraphData.edges.filter(e => visibleIds.has(e.source_id) && visibleIds.has(e.target_id)),
    }
  }, [allGraphData, timeline, timelineMax])

  const handleAsk = async (question: string) => {
    setQueryLoading(true)
    setQueryResult(null)
    setHighlightIds(new Set())
    setSelectedNode(null)
    try {
      const result = await queryMemories(question)
      setQueryResult(result)
      setHighlightIds(new Set(result.source_nodes.map((n) => n.id)))
    } catch {
      setError("Query failed. Please try again.")
    }
    setQueryLoading(false)
  }

  const handleIngest = async () => {
    setIngesting(true)
    try {
      await triggerIngest()
      await triggerSurface()
      await loadGraph()
      setTimeline(timelineMax)
    } catch {
      setError("Harvest failed. Check backend connection.")
    }
    setIngesting(false)
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, ease: "easeOut" }}
      className="h-[calc(100vh-6rem)] flex flex-col bg-[#0f1117] rounded-lg border border-[#2a2d3a] overflow-hidden"
    >
      <header className="flex flex-col sm:flex-row items-stretch sm:items-center gap-2 px-4 sm:px-6 py-3 border-b border-[#2a2d3a]">
        <div className="flex items-center justify-between">
          <h1 className="text-lg font-bold tracking-tight shrink-0">
            <span className="text-[#6c63ff]">E</span>ngram
          </h1>
          <motion.button
            whileTap={{ scale: 0.95 }}
            whileHover={{ scale: 1.02 }}
            onClick={handleIngest}
            disabled={ingesting}
            className="sm:hidden text-xs bg-[#1a1d27] border border-[#2a2d3a] hover:border-[#6c63ff] px-3 py-1.5 rounded transition-colors"
          >
            {ingesting ? "..." : "Harvest"}
          </motion.button>
        </div>
        <AskBar onAsk={handleAsk} loading={queryLoading} />
        <motion.button
          whileTap={{ scale: 0.95 }}
          whileHover={{ scale: 1.02 }}
          onClick={handleIngest}
          disabled={ingesting}
          className="hidden sm:inline-block text-xs bg-[#1a1d27] border border-[#2a2d3a] hover:border-[#6c63ff] px-3 py-1.5 rounded transition-colors shrink-0"
        >
          {ingesting ? "Ingesting..." : "Harvest"}
        </motion.button>
      </header>

      <main className="flex-1 flex overflow-hidden flex-col md:flex-row relative">
        <div className="flex-1 relative overflow-hidden">
          {graphLoading ? (
            <div className="flex items-center justify-center h-full">
              <div className="w-8 h-8 border-2 border-[#2a2d3a] border-t-[#6c63ff] rounded-full animate-spin" />
            </div>
          ) : filteredGraph.nodes.length === 0 ? (
            <div className="flex flex-col items-center justify-center h-full text-[#8b949e]">
              <p className="text-lg font-medium mb-1">No memories yet</p>
              <p className="text-sm">Click <span className="text-[#6c63ff]">Harvest</span> to seed the graph</p>
            </div>
          ) : (
            <ForceGraph
              nodes={filteredGraph.nodes}
              edges={filteredGraph.edges}
              highlightIds={highlightIds}
              onNodeClick={(node) => { setSelectedNode(node); setQueryResult(null) }}
            />
          )}
          <Legend />
          {queryResult && (
            <div className="absolute bottom-20 left-4 right-4 bg-[#1a1d27] border border-[#2a2d3a] rounded-lg p-4 max-w-lg">
              <p className="text-sm text-[#8b949e] mb-1">Answer</p>
              <p className="text-sm whitespace-pre-wrap">{queryResult.answer}</p>
            </div>
          )}
        </div>
        <div className="hidden md:block">
          <NodePanel node={selectedNode} onClose={() => { setSelectedNode(null); setHighlightIds(new Set()); setQueryResult(null) }} />
        </div>
        {selectedNode && (
          <div className="md:hidden fixed inset-0 z-50 bg-black/50" onClick={() => { setSelectedNode(null); setHighlightIds(new Set()); setQueryResult(null) }}>
            <div className="absolute bottom-0 w-full max-h-[60vh] overflow-y-auto rounded-t-xl" onClick={(e) => e.stopPropagation()}>
              <NodePanel node={selectedNode} onClose={() => { setSelectedNode(null); setHighlightIds(new Set()); setQueryResult(null) }} />
            </div>
          </div>
        )}
      </main>

      <TimelineSlider
        min={timelineMin}
        max={timelineMax}
        value={timeline}
        onChange={setTimeline}
        earliestDate={earliestDate}
      />

      {error && <Toast message={error} onDismiss={() => setError(null)} />}
    </motion.div>
  )
}
