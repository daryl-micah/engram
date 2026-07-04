"use client"

import { useState, useEffect, useCallback, useMemo, useRef } from "react"
import { motion, AnimatePresence } from "framer-motion"
import { Sparkles, RefreshCw, Network, GitBranch, Layers } from "lucide-react"
import ForceGraph from "@/components/ForceGraph"
import AskBar from "@/components/AskBar"
import NodePanel from "@/components/NodePanel"
import TimelineSlider from "@/components/TimelineSlider"
import Legend from "@/components/Legend"
import { fetchGraph, queryMemories, triggerIngest, triggerSurface } from "@/lib/api"
import type { EngramNode, GraphData, QueryResult } from "@/lib/api"
import { toast } from "sonner"
import { useAuth, useClerk } from "@clerk/nextjs"

function computeTimelineMax(nodes: EngramNode[]): number {
  const timestamps = nodes
    .map((n) => (n.created_at ? new Date(n.created_at).getTime() : 0))
    .filter((t) => t > 0)
  if (timestamps.length === 0) return 0
  const min = Math.min(...timestamps)
  const max = Math.max(...timestamps)
  return Math.max(1, Math.ceil((max - min) / (1000 * 60 * 60 * 24)))
}

export default function Home() {
  const [allGraphData, setAllGraphData] = useState<GraphData>({ nodes: [], edges: [] })
  const [selectedNode, setSelectedNode] = useState<EngramNode | null>(null)
  const [highlightIds, setHighlightIds] = useState<Set<string>>(new Set())
  const [queryResult, setQueryResult] = useState<QueryResult | null>(null)
  const [queryLoading, setQueryLoading] = useState(false)
  const [timeline, setTimeline] = useState(100)
  const [ingesting, setIngesting] = useState(false)
  const [graphLoading, setGraphLoading] = useState(true)

  const { isSignedIn } = useAuth()
  const clerk = useClerk()

  const loadGraph = useCallback(async (signal?: AbortSignal): Promise<GraphData | null> => {
    setGraphLoading(true)
    try {
      const data = await fetchGraph(signal)
      setAllGraphData(data)
      return data
    } catch (err) {
      // A cancelled request (unmount / superseded) is expected — don't alarm the user.
      if ((err as Error)?.name !== "AbortError") toast.error("Failed to load graph data")
      return null
    } finally {
      if (!signal?.aborted) setGraphLoading(false)
    }
  }, [])

  useEffect(() => {
    const controller = new AbortController()
    loadGraph(controller.signal)
    return () => controller.abort()
  }, [loadGraph])

  // Tracks the in-flight query so a newer question cancels an older one,
  // preventing out-of-order responses from clobbering fresher results.
  const queryController = useRef<AbortController | null>(null)

  const clearSelection = useCallback(() => {
    setSelectedNode(null)
    setHighlightIds(new Set())
    setQueryResult(null)
  }, [])

  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if (e.key === "Escape") clearSelection()
    }
    window.addEventListener("keydown", handler)
    return () => window.removeEventListener("keydown", handler)
  }, [clearSelection])

  const { timelineMax, earliestDate } = useMemo(() => {
    const timestamps = allGraphData.nodes
      .map((n) => (n.created_at ? new Date(n.created_at).getTime() : 0))
      .filter((t) => t > 0)
    if (timestamps.length === 0) return { timelineMax: 0, earliestDate: "" }
    const min = Math.min(...timestamps)
    return {
      timelineMax: computeTimelineMax(allGraphData.nodes),
      earliestDate: new Date(min).toLocaleDateString(),
    }
  }, [allGraphData])

  const filteredGraph = useMemo(() => {
    if (allGraphData.nodes.length === 0 || timelineMax === 0) return allGraphData
    const timestamps = allGraphData.nodes
      .map((n) => (n.created_at ? new Date(n.created_at).getTime() : 0))
      .filter((t) => t > 0)
    const minDate = Math.min(...timestamps)
    const cutoffMs = minDate + timeline * (1000 * 60 * 60 * 24)
    const visibleIds = new Set(
      allGraphData.nodes
        // Undated nodes have no place on the timeline — keep them always visible
        // rather than silently dropping them (and their edges).
        .filter((n) => !n.created_at || new Date(n.created_at).getTime() <= cutoffMs)
        .map((n) => n.id)
    )
    return {
      nodes: allGraphData.nodes.filter((n) => visibleIds.has(n.id)),
      edges: allGraphData.edges.filter((e) => visibleIds.has(e.source_id) && visibleIds.has(e.target_id)),
    }
  }, [allGraphData, timeline, timelineMax])

  const typeCount = useMemo(
    () => new Set(filteredGraph.nodes.map((n) => n.type)).size,
    [filteredGraph]
  )

  const handleAsk = async (question: string) => {
    // Cancel any query still in flight so its late response can't overwrite this one.
    queryController.current?.abort()
    const controller = new AbortController()
    queryController.current = controller

    setQueryLoading(true)
    setQueryResult(null)
    setHighlightIds(new Set())
    setSelectedNode(null)
    try {
      const result = await queryMemories(question, controller.signal)
      setQueryResult(result)
      setHighlightIds(new Set(result.source_nodes.map((n) => n.id)))
    } catch (err) {
      if ((err as Error)?.name !== "AbortError") toast.error("Query failed. Please try again.")
    } finally {
      if (!controller.signal.aborted) setQueryLoading(false)
    }
  }

  const handleIngest = async () => {
    if (!isSignedIn) {
      toast.info("Sign in to harvest memory")
      clerk.openSignIn()
      return
    }
    setIngesting(true)
    try {
      await triggerIngest()
      await triggerSurface()
      const data = await loadGraph()
      // Compute the new max from the freshly loaded data — `timelineMax` from
      // the render closure is still the pre-ingest value at this point.
      if (data) setTimeline(computeTimelineMax(data.nodes))
      toast.success("Memory harvested and connected")
    } catch {
      toast.error("Harvest failed. Check backend connection.")
    }
    setIngesting(false)
  }

  const stats = [
    { icon: Network, label: "Memories", value: filteredGraph.nodes.length },
    { icon: GitBranch, label: "Links", value: filteredGraph.edges.length },
    { icon: Layers, label: "Types", value: typeCount },
  ]

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, ease: [0.22, 1, 0.36, 1] }}
      className="mx-auto flex h-[calc(100vh-7.5rem)] max-w-screen-2xl flex-col overflow-hidden rounded-2xl glass-strong shadow-glow"
    >
      {/* Header */}
      <header className="flex flex-col gap-3 border-b border-white/5 px-4 py-3 sm:flex-row sm:items-center sm:px-5">
        <div className="flex items-center justify-between gap-3">
          <div className="flex flex-col">
            <h1 className="text-sm font-semibold tracking-tight">Knowledge Graph</h1>
            <p className="text-xs text-muted-foreground">Your project&apos;s living memory</p>
          </div>
          <button
            onClick={handleIngest}
            disabled={ingesting}
            className="flex items-center gap-1.5 rounded-lg border border-white/10 bg-white/[0.03] px-3 py-1.5 text-xs font-medium transition-colors hover:border-brand-violet/50 hover:text-white disabled:opacity-50 sm:hidden"
          >
            <RefreshCw className={`h-3.5 w-3.5 ${ingesting ? "animate-spin" : ""}`} />
            {ingesting ? "..." : "Harvest"}
          </button>
        </div>

        <div className="flex-1">
          <AskBar onAsk={handleAsk} loading={queryLoading} />
        </div>

        <div className="hidden items-center gap-2 sm:flex">
          <div className="flex items-center gap-1 rounded-lg border border-white/5 bg-white/[0.02] px-1 py-1">
            {stats.map((s) => (
              <div key={s.label} className="flex items-center gap-1.5 px-2" title={s.label}>
                <s.icon className="h-3.5 w-3.5 text-brand-violet" />
                <span className="text-xs font-semibold tabular-nums">{s.value}</span>
              </div>
            ))}
          </div>
          <motion.button
            whileTap={{ scale: 0.96 }}
            whileHover={{ scale: 1.03 }}
            onClick={handleIngest}
            disabled={ingesting}
            className="flex items-center gap-1.5 rounded-lg bg-gradient-to-r from-brand-violet to-brand-indigo px-3.5 py-2 text-xs font-semibold text-white shadow-glow transition-opacity hover:opacity-90 disabled:opacity-50"
          >
            <RefreshCw className={`h-3.5 w-3.5 ${ingesting ? "animate-spin" : ""}`} />
            {ingesting ? "Harvesting…" : "Harvest"}
          </motion.button>
        </div>
      </header>

      {/* Main */}
      <main className="relative flex flex-1 flex-col overflow-hidden md:flex-row">
        <div className="relative flex-1 overflow-hidden">
          {/* radial focus glow behind the graph */}
          <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_50%_45%,rgba(124,108,255,0.10),transparent_60%)]" />

          {graphLoading ? (
            <div className="flex h-full flex-col items-center justify-center gap-3">
              <div className="h-9 w-9 animate-spin rounded-full border-2 border-white/10 border-t-brand-violet" />
              <p className="text-xs text-muted-foreground">Loading memories…</p>
            </div>
          ) : filteredGraph.nodes.length === 0 ? (
            <div className="flex h-full flex-col items-center justify-center px-6 text-center">
              <div className="mb-4 grid h-16 w-16 place-items-center rounded-2xl border border-white/10 bg-white/[0.03]">
                <Sparkles className="h-7 w-7 text-brand-violet" />
              </div>
              <p className="text-lg font-semibold">No memories yet</p>
              <p className="mt-1 max-w-xs text-sm text-muted-foreground">
                Click <span className="font-medium text-brand-violet">Harvest</span> to pull in signals from
                your integrations and seed the graph.
              </p>
              <motion.button
                whileTap={{ scale: 0.96 }}
                whileHover={{ scale: 1.03 }}
                onClick={handleIngest}
                disabled={ingesting}
                className="mt-5 flex items-center gap-1.5 rounded-lg bg-gradient-to-r from-brand-violet to-brand-indigo px-4 py-2 text-sm font-semibold text-white shadow-glow disabled:opacity-50"
              >
                <RefreshCw className={`h-4 w-4 ${ingesting ? "animate-spin" : ""}`} />
                {ingesting ? "Harvesting…" : "Harvest memory"}
              </motion.button>
            </div>
          ) : (
            <ForceGraph
              nodes={filteredGraph.nodes}
              edges={filteredGraph.edges}
              highlightIds={highlightIds}
              onNodeClick={(node) => {
                setSelectedNode(node)
                setQueryResult(null)
              }}
            />
          )}

          {filteredGraph.nodes.length > 0 && <Legend />}

          {/* Query answer card */}
          <AnimatePresence>
            {queryResult && (
              <motion.div
                initial={{ opacity: 0, y: 20, scale: 0.98 }}
                animate={{ opacity: 1, y: 0, scale: 1 }}
                exit={{ opacity: 0, y: 10, scale: 0.98 }}
                transition={{ type: "spring", stiffness: 300, damping: 28 }}
                className="absolute bottom-4 left-4 right-4 mx-auto max-w-xl rounded-xl glass-strong p-4 shadow-glow sm:right-auto"
              >
                <div className="mb-2 flex items-center gap-2">
                  <span className="grid h-6 w-6 place-items-center rounded-md bg-gradient-to-br from-brand-violet to-brand-indigo">
                    <Sparkles className="h-3.5 w-3.5 text-white" />
                  </span>
                  <p className="text-xs font-semibold uppercase tracking-wide text-brand-violet">Answer</p>
                  <button
                    onClick={clearSelection}
                    className="ml-auto text-xs text-muted-foreground hover:text-foreground"
                  >
                    Clear
                  </button>
                </div>
                <p className="whitespace-pre-wrap text-sm leading-relaxed text-foreground/90">
                  {queryResult.answer}
                </p>
                {queryResult.source_nodes.length > 0 && (
                  <div className="mt-3 flex flex-wrap gap-1.5 border-t border-white/5 pt-3">
                    <span className="text-[11px] text-muted-foreground">Sources:</span>
                    {queryResult.source_nodes.slice(0, 6).map((n) => (
                      <button
                        key={n.id}
                        onClick={() => setSelectedNode(n)}
                        className="rounded-full border border-white/10 bg-white/[0.03] px-2 py-0.5 text-[11px] text-foreground/80 transition-colors hover:border-brand-violet/50 hover:text-white"
                      >
                        {n.label.length > 24 ? n.label.slice(0, 24) + "…" : n.label}
                      </button>
                    ))}
                  </div>
                )}
              </motion.div>
            )}
          </AnimatePresence>
        </div>

        {/* Desktop node panel */}
        <div className="hidden md:block">
          <AnimatePresence>
            {selectedNode && <NodePanel node={selectedNode} onClose={clearSelection} />}
          </AnimatePresence>
        </div>

        {/* Mobile node panel */}
        <AnimatePresence>
          {selectedNode && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm md:hidden"
              onClick={clearSelection}
            >
              <div
                className="absolute bottom-0 max-h-[65vh] w-full overflow-y-auto"
                onClick={(e) => e.stopPropagation()}
              >
                <NodePanel node={selectedNode} onClose={clearSelection} mobile />
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </main>

      <TimelineSlider
        min={0}
        max={timelineMax}
        value={timeline}
        onChange={setTimeline}
        earliestDate={earliestDate}
        count={filteredGraph.nodes.length}
      />
    </motion.div>
  )
}
