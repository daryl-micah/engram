export interface EngramNode {
  id: string
  type: "Decision" | "Bug" | "Fix" | "Convention" | "Person" | "Feature"
  label: string
  summary: string
  source: string
  source_url: string
  content: Record<string, unknown>
  created_at: string | null
  tags: string[]
}

export interface EdgeDef {
  source_id: string
  target_id: string
  relationship: string
  weight: number
}

export interface GraphData {
  nodes: EngramNode[]
  edges: EdgeDef[]
}

export interface QueryResult {
  answer: string
  source_nodes: EngramNode[]
}

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"

export async function fetchGraph(): Promise<GraphData> {
  const res = await fetch(`${API}/api/graph`)
  if (!res.ok) throw new Error("failed to fetch graph")
  return res.json()
}

export async function queryMemories(question: string): Promise<QueryResult> {
  const res = await fetch(`${API}/api/query`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  })
  if (!res.ok) throw new Error("query failed")
  return res.json()
}

export async function triggerIngest(): Promise<{ ingested: number }> {
  const res = await fetch(`${API}/api/ingest`, { method: "POST" })
  return res.json()
}

export async function triggerSurface(): Promise<Record<string, unknown>> {
  const res = await fetch(`${API}/api/surface`, { method: "POST" })
  return res.json()
}
