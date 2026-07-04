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

export interface IntegrationInfo {
  name: string
  display_name: string
  status: "configured" | "missing" | "error"
  enabled: boolean
  mock_mode: boolean
}

export interface IntegrationsResponse {
  integrations: IntegrationInfo[]
}

export interface IntegrationToggleResponse {
  name: string
  enabled: boolean
}

export interface IntegrationTestResponse {
  name: string
  success: boolean
  message: string
}

// BFF API routes (Next.js API routes proxying to backend)
const API = "/api"

export async function fetchGraph(): Promise<GraphData> {
  const res = await fetch(`${API}/graph`, {
    cache: 'no-store',
  })
  if (!res.ok) throw new Error("failed to fetch graph")
  return res.json()
}

export async function queryMemories(question: string): Promise<QueryResult> {
  const res = await fetch(`${API}/query`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  })
  if (!res.ok) throw new Error("query failed")
  return res.json()
}

export async function triggerIngest(): Promise<{ ingested: number }> {
  const res = await fetch(`${API}/ingest`, { method: "POST" })
  if (!res.ok) throw new Error("ingest failed")
  return res.json()
}

export async function triggerSurface(): Promise<Record<string, unknown>> {
  const res = await fetch(`${API}/surface`, { method: "POST" })
  if (!res.ok) throw new Error("surface failed")
  return res.json()
}

export async function getIntegrations(): Promise<IntegrationsResponse> {
  const res = await fetch(`${API}/integrations`, { cache: 'no-store' })
  if (!res.ok) throw new Error("failed to fetch integrations")
  return res.json()
}

export async function toggleIntegration(name: string): Promise<IntegrationToggleResponse> {
  const res = await fetch(`${API}/integrations/${name}/toggle`, { method: "POST" })
  if (!res.ok) throw new Error("failed to toggle integration")
  return res.json()
}

export async function testIntegration(name: string): Promise<IntegrationTestResponse> {
  const res = await fetch(`${API}/integrations/${name}/test`, { method: "POST" })
  if (!res.ok) throw new Error("failed to test integration")
  return res.json()
}
