"use client"

import { useEffect, useRef, useCallback, useState } from "react"
import * as d3 from "d3"
import type { EngramNode, EdgeDef } from "@/lib/api"

interface Props {
  nodes: EngramNode[]
  edges: EdgeDef[]
  highlightIds: Set<string>
  onNodeClick: (node: EngramNode) => void
}

type SimNode = EngramNode & d3.SimulationNodeDatum

const COLORS: Record<string, string> = {
  Decision: "#ff8c00",
  Bug: "#e63946",
  Fix: "#2ecc71",
  Feature: "#3498db",
  Person: "#cccccc",
  Convention: "#9b59b6",
}

export default function ForceGraph({ nodes, edges, highlightIds, onNodeClick }: Props) {
  const svgRef = useRef<SVGSVGElement>(null)
  const containerRef = useRef<HTMLDivElement>(null)
  const [tooltip, setTooltip] = useState<{ x: number; y: number; text: string } | null>(null)

  const ticked = useCallback((simulation: any, link: any, edgeLabel: any, node: any, label: any) => {
    link
      .attr("x1", (d: any) => d.source.x)
      .attr("y1", (d: any) => d.source.y)
      .attr("x2", (d: any) => d.target.x)
      .attr("y2", (d: any) => d.target.y)
    edgeLabel
      .attr("x", (d: any) => (d.source.x + d.target.x) / 2)
      .attr("y", (d: any) => (d.source.y + d.target.y) / 2)
    node.attr("cx", (d: any) => d.x).attr("cy", (d: any) => d.y)
    label.attr("x", (d: any) => d.x).attr("y", (d: any) => d.y)
  }, [])

  useEffect(() => {
    if (!svgRef.current || !containerRef.current) return

    const width = containerRef.current.clientWidth
    const height = containerRef.current.clientHeight
    const svg = d3.select(svgRef.current)
    svg.selectAll("*").remove()

    const nodeMap = new Map(nodes.map((n) => [n.id, n]))

    const simNodes: SimNode[] = nodes.map((n) => ({ ...n }))
    const simLinks = edges
      .filter((e) => nodeMap.has(e.source_id) && nodeMap.has(e.target_id))
      .map((e) => ({ source: e.source_id, target: e.target_id, relationship: e.relationship }))

    const simulation = d3
      .forceSimulation<SimNode>(simNodes)
      .force("link", d3.forceLink(simLinks).id((d: any) => d.id).distance(120))
      .force("charge", d3.forceManyBody().strength(-250))
      .force("center", d3.forceCenter(width / 2, height / 2))
      .force("collision", d3.forceCollide(30))

    const link = svg
      .append("g")
      .selectAll("line")
      .data(simLinks)
      .join("line")
      .attr("stroke", "#2a2d3a")
      .attr("stroke-width", 1.5)
      .attr("opacity", 0.6)
      .style("cursor", "pointer")
      .on("mouseover", function (event: any, d: any) {
        d3.select(this).attr("stroke", "#6c63ff").attr("stroke-width", 3).attr("opacity", 1)
        edgeLabel.filter((e: any) => e === d).attr("opacity", 1)
        setTooltip({ x: event.offsetX, y: event.offsetY - 10, text: d.relationship })
        node
          .filter((n: any) => n.id === (d.source.id || d.source) || n.id === (d.target.id || d.target))
          .attr("stroke", "#6c63ff")
          .attr("stroke-width", 3)
      })
      .on("mousemove", function (event: any) {
        setTooltip(prev => prev ? { ...prev, x: event.offsetX, y: event.offsetY - 10 } : null)
      })
      .on("mouseout", function () {
        d3.select(this).attr("stroke", "#2a2d3a").attr("stroke-width", 1.5).attr("opacity", 0.6)
        edgeLabel.attr("opacity", 0.4)
        setTooltip(null)
        node
          .attr("stroke", (d: any) => (highlightIds.has(d.id) ? "#fff" : "transparent"))
          .attr("stroke-width", 3)
      })

    const edgeLabel = svg
      .append("g")
      .selectAll("text")
      .data(simLinks)
      .join("text")
      .text((d: any) => d.relationship)
      .attr("font-size", 9)
      .attr("fill", "#6c63ff")
      .attr("opacity", 0.4)
      .attr("text-anchor", "middle")
      .attr("dy", -6)
      .style("pointer-events", "none")

    const node = svg
      .append("g")
      .selectAll("circle")
      .data(simNodes)
      .join("circle")
      .attr("r", 10)
      .attr("fill", (d: any) => COLORS[d.type] || "#888")
      .attr("stroke", (d: any) => (highlightIds.has(d.id) ? "#fff" : "transparent"))
      .attr("stroke-width", 3)
      .style("cursor", "pointer")
      .on("click", (_: any, d: any) => onNodeClick(d))
      .call(
        d3.drag<any, SimNode>()
          .on("start", (e, d: any) => { if (!e.active) simulation.alphaTarget(0.3).restart(); d.fx = d.x; d.fy = d.y })
          .on("drag", (e, d: any) => { d.fx = e.x; d.fy = e.y })
          .on("end", (e, d: any) => { if (!e.active) simulation.alphaTarget(0); d.fx = null; d.fy = null })
      )

    const label = svg
      .append("g")
      .selectAll("text")
      .data(simNodes)
      .join("text")
      .text((d: any) => d.label.length > 20 ? d.label.slice(0, 20) + "…" : d.label)
      .attr("font-size", 10)
      .attr("dx", 14)
      .attr("dy", 4)
      .attr("fill", "#8b949e")
      .style("pointer-events", "none")

    simulation.on("tick", () => ticked(simulation, link as any, edgeLabel as any, node as any, label as any))

    return () => { simulation.stop() }
  }, [nodes, edges, highlightIds, onNodeClick, ticked])

  return (
    <div ref={containerRef} className="w-full h-full relative">
      <svg ref={svgRef} className="w-full h-full" />
      {tooltip && (
        <div
          className="absolute pointer-events-none bg-[#1a1d27] border border-[#6c63ff] text-xs text-[#e1e4e8] px-2 py-1 rounded shadow-lg whitespace-nowrap z-50"
          style={{ left: tooltip.x, top: tooltip.y }}
        >
          {tooltip.text}
        </div>
      )}
    </div>
  )
}
