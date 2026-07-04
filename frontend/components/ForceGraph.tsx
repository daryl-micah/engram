"use client"

import { useEffect, useRef, useState } from "react"
import * as d3 from "d3"
import type { EngramNode, EdgeDef } from "@/lib/api"

interface Props {
  nodes: EngramNode[]
  edges: EdgeDef[]
  highlightIds: Set<string>
  onNodeClick: (node: EngramNode) => void
}

type SimNode = EngramNode & d3.SimulationNodeDatum & { degree: number }

// Node type -> [core color, glow color]
export const TYPE_COLORS: Record<string, string> = {
  Decision: "#ff9f43",
  Bug: "#ff5c7a",
  Fix: "#2ee6a6",
  Feature: "#4d9bff",
  Person: "#c9d1e6",
  Convention: "#b57bff",
}

export default function ForceGraph({ nodes, edges, highlightIds, onNodeClick }: Props) {
  const svgRef = useRef<SVGSVGElement>(null)
  const containerRef = useRef<HTMLDivElement>(null)
  const [tooltip, setTooltip] = useState<{ x: number; y: number; text: string } | null>(null)

  // Keep latest callbacks/highlight without re-running the whole simulation
  const highlightRef = useRef(highlightIds)
  const onNodeClickRef = useRef(onNodeClick)
  highlightRef.current = highlightIds
  onNodeClickRef.current = onNodeClick

  useEffect(() => {
    if (!svgRef.current || !containerRef.current) return

    const width = containerRef.current.clientWidth
    const height = containerRef.current.clientHeight
    const svg = d3.select(svgRef.current)
    svg.selectAll("*").remove()

    const nodeMap = new Map(nodes.map((n) => [n.id, n]))

    // degree for sizing
    const degree = new Map<string, number>()
    edges.forEach((e) => {
      if (nodeMap.has(e.source_id) && nodeMap.has(e.target_id)) {
        degree.set(e.source_id, (degree.get(e.source_id) ?? 0) + 1)
        degree.set(e.target_id, (degree.get(e.target_id) ?? 0) + 1)
      }
    })
    const radiusFor = (d: SimNode) => 8 + Math.min(10, (degree.get(d.id) ?? 0) * 2)

    const simNodes: SimNode[] = nodes.map((n) => ({ ...n, degree: degree.get(n.id) ?? 0 }))
    const simLinks = edges
      .filter((e) => nodeMap.has(e.source_id) && nodeMap.has(e.target_id))
      .map((e) => ({ source: e.source_id, target: e.target_id, relationship: e.relationship }))

    // ---- defs: glow filter + per-type radial gradients + arrow marker ----
    const defs = svg.append("defs")

    const glow = defs.append("filter").attr("id", "node-glow").attr("x", "-80%").attr("y", "-80%").attr("width", "260%").attr("height", "260%")
    glow.append("feGaussianBlur").attr("stdDeviation", 4).attr("result", "blur")
    const feMerge = glow.append("feMerge")
    feMerge.append("feMergeNode").attr("in", "blur")
    feMerge.append("feMergeNode").attr("in", "SourceGraphic")

    Object.entries(TYPE_COLORS).forEach(([type, color]) => {
      const grad = defs
        .append("radialGradient")
        .attr("id", `grad-${type}`)
        .attr("cx", "35%")
        .attr("cy", "30%")
      grad.append("stop").attr("offset", "0%").attr("stop-color", d3.color(color)!.brighter(1.1).toString())
      grad.append("stop").attr("offset", "60%").attr("stop-color", color)
      grad.append("stop").attr("offset", "100%").attr("stop-color", d3.color(color)!.darker(0.9).toString())
    })

    const zoomLayer = svg.append("g")

    const simulation = d3
      .forceSimulation<SimNode>(simNodes)
      .force("link", d3.forceLink(simLinks).id((d: any) => d.id).distance(130).strength(0.35))
      .force("charge", d3.forceManyBody().strength(-320))
      .force("center", d3.forceCenter(width / 2, height / 2))
      .force("x", d3.forceX(width / 2).strength(0.04))
      .force("y", d3.forceY(height / 2).strength(0.04))
      .force("collision", d3.forceCollide<SimNode>().radius((d) => radiusFor(d) + 14))

    // ---- links ----
    const link = zoomLayer
      .append("g")
      .attr("fill", "none")
      .selectAll("path")
      .data(simLinks)
      .join("path")
      .attr("stroke", "#8b8fa8")
      .attr("stroke-width", 1.3)
      .attr("stroke-opacity", 0.22)
      .style("cursor", "pointer")
      .on("mouseover", function (event: any, d: any) {
        d3.select(this).attr("stroke", "#8b7bff").attr("stroke-width", 2.4).attr("stroke-opacity", 0.9)
        edgeLabel.filter((e: any) => e === d).attr("opacity", 1)
        const [mx, my] = d3.pointer(event, containerRef.current)
        setTooltip({ x: mx, y: my - 14, text: d.relationship })
      })
      .on("mousemove", function (event: any) {
        const [mx, my] = d3.pointer(event, containerRef.current)
        setTooltip((prev) => (prev ? { ...prev, x: mx, y: my - 14 } : null))
      })
      .on("mouseout", function () {
        d3.select(this).attr("stroke", "#8b8fa8").attr("stroke-width", 1.3).attr("stroke-opacity", 0.22)
        edgeLabel.attr("opacity", 0)
        setTooltip(null)
      })

    const edgeLabel = zoomLayer
      .append("g")
      .selectAll("text")
      .data(simLinks)
      .join("text")
      .text((d: any) => d.relationship)
      .attr("font-size", 9)
      .attr("font-weight", 500)
      .attr("fill", "#c9c2ff")
      .attr("opacity", 0)
      .attr("text-anchor", "middle")
      .attr("paint-order", "stroke")
      .attr("stroke", "#0b0c14")
      .attr("stroke-width", 3)
      .style("pointer-events", "none")

    // ---- nodes ----
    const nodeG = zoomLayer
      .append("g")
      .selectAll("g")
      .data(simNodes)
      .join("g")
      .style("cursor", "pointer")
      .on("click", (_: any, d: any) => onNodeClickRef.current(d))
      .call(
        d3
          .drag<any, SimNode>()
          .on("start", (e, d: any) => {
            if (!e.active) simulation.alphaTarget(0.3).restart()
            d.fx = d.x
            d.fy = d.y
          })
          .on("drag", (e, d: any) => {
            d.fx = e.x
            d.fy = e.y
          })
          .on("end", (e, d: any) => {
            if (!e.active) simulation.alphaTarget(0)
            d.fx = null
            d.fy = null
          })
      )
      .on("mouseover", function () {
        d3.select(this).select("circle.core").transition().duration(150).attr("transform", "scale(1.18)")
        d3.select(this).select("text").attr("fill", "#f0f2ff")
      })
      .on("mouseout", function () {
        d3.select(this).select("circle.core").transition().duration(150).attr("transform", "scale(1)")
        d3.select(this).select("text").attr("fill", "#9aa2b8")
      })

    // subtle outer halo ring
    nodeG
      .append("circle")
      .attr("class", "halo")
      .attr("r", (d) => radiusFor(d) + 5)
      .attr("fill", (d) => TYPE_COLORS[d.type] || "#888")
      .attr("opacity", 0.14)

    nodeG
      .append("circle")
      .attr("class", "core")
      .attr("r", (d) => radiusFor(d))
      .attr("fill", (d) => `url(#grad-${d.type})`)
      .attr("filter", "url(#node-glow)")
      .attr("stroke", "#0b0c14")
      .attr("stroke-width", 1.5)

    // highlight ring (driven by highlightIds without full re-render)
    nodeG
      .append("circle")
      .attr("class", "ring")
      .attr("r", (d) => radiusFor(d) + 4)
      .attr("fill", "none")
      .attr("stroke", "#ffffff")
      .attr("stroke-width", 2)
      .attr("stroke-opacity", 0)

    const label = nodeG
      .append("text")
      .text((d: any) => (d.label.length > 22 ? d.label.slice(0, 22) + "…" : d.label))
      .attr("font-size", 11)
      .attr("font-weight", 500)
      .attr("dy", (d) => radiusFor(d) + 15)
      .attr("text-anchor", "middle")
      .attr("fill", "#9aa2b8")
      .attr("paint-order", "stroke")
      .attr("stroke", "#0b0c14")
      .attr("stroke-width", 3)
      .style("pointer-events", "none")

    const applyHighlight = () => {
      const hi = highlightRef.current
      const any = hi.size > 0
      nodeG.attr("opacity", (d) => (!any || hi.has(d.id) ? 1 : 0.25))
      nodeG.select("circle.ring").attr("stroke-opacity", (d: any) => (hi.has(d.id) ? 0.95 : 0))
      link.attr("stroke-opacity", (d: any) => {
        if (!any) return 0.22
        const s = d.source.id ?? d.source
        const t = d.target.id ?? d.target
        return hi.has(s) && hi.has(t) ? 0.75 : 0.06
      })
      link.attr("stroke", (d: any) => {
        if (!any) return "#8b8fa8"
        const s = d.source.id ?? d.source
        const t = d.target.id ?? d.target
        return hi.has(s) && hi.has(t) ? "#8b7bff" : "#8b8fa8"
      })
    }
    ;(svgRef.current as any).__applyHighlight = applyHighlight
    applyHighlight()

    // ---- zoom / pan ----
    const zoom = d3
      .zoom<SVGSVGElement, unknown>()
      .scaleExtent([0.3, 3])
      .on("zoom", (event) => zoomLayer.attr("transform", event.transform.toString()))
    svg.call(zoom as any).on("dblclick.zoom", null)

    simulation.on("tick", () => {
      link.attr("d", (d: any) => {
        const dx = d.target.x - d.source.x
        const dy = d.target.y - d.source.y
        const dr = Math.hypot(dx, dy) * 1.9
        return `M${d.source.x},${d.source.y}A${dr},${dr} 0 0,1 ${d.target.x},${d.target.y}`
      })
      edgeLabel
        .attr("x", (d: any) => (d.source.x + d.target.x) / 2)
        .attr("y", (d: any) => (d.source.y + d.target.y) / 2)
      nodeG.attr("transform", (d: any) => `translate(${d.x},${d.y})`)
      label.attr("transform", "")
    })

    // entrance
    nodeG.attr("opacity", 0)
    nodeG
      .transition()
      .delay((_, i) => Math.min(i * 12, 500))
      .duration(400)
      .attr("opacity", 1)
      .on("end", applyHighlight)

    return () => {
      simulation.stop()
    }
  }, [nodes, edges])

  // Re-apply highlight styling when highlightIds changes (no sim rebuild)
  useEffect(() => {
    const fn = (svgRef.current as any)?.__applyHighlight
    if (fn) fn()
  }, [highlightIds])

  return (
    <div ref={containerRef} className="graph-container relative h-full w-full">
      <svg ref={svgRef} className="h-full w-full" />
      {tooltip && (
        <div
          className="pointer-events-none absolute z-50 -translate-x-1/2 whitespace-nowrap rounded-md border border-brand-violet/40 bg-popover/90 px-2 py-1 text-[11px] font-medium text-foreground shadow-lg backdrop-blur"
          style={{ left: tooltip.x, top: tooltip.y }}
        >
          {tooltip.text}
        </div>
      )}
    </div>
  )
}
