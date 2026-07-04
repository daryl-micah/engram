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

export interface IntegrationField {
  key: string
  label: string
  type: "password" | "text"
  required: boolean
  placeholder: string
  help: string
}

export interface IntegrationInfo {
  name: string
  display_name: string
  status: "configured" | "missing" | "error"
  enabled: boolean
  mock_mode: boolean
  connected: boolean
  via_env: boolean
  fields: IntegrationField[]
  docs_url: string
}

export interface IntegrationsResponse {
  integrations: IntegrationInfo[]
}

export interface IntegrationConnectResponse {
  name: string
  connected: boolean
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

export async function fetchGraph(signal?: AbortSignal): Promise<GraphData> {
  const res = await fetch(`${API}/graph`, {
    cache: 'no-store',
    signal,
  })
  if (!res.ok) throw new Error("failed to fetch graph")
  const data = await res.json()
  // Never trust the wire shape: default missing/malformed collections to [] so
  // downstream `.map`/`.filter` can't throw on an unexpected payload.
  return {
    nodes: Array.isArray(data?.nodes) ? data.nodes : [],
    edges: Array.isArray(data?.edges) ? data.edges : [],
  }
}

export async function queryMemories(question: string, signal?: AbortSignal): Promise<QueryResult> {
  const res = await fetch(`${API}/query`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
    signal,
  })
  if (!res.ok) throw new Error("query failed")
  const data = await res.json()
  return {
    answer: typeof data?.answer === "string" ? data.answer : "",
    source_nodes: Array.isArray(data?.source_nodes) ? data.source_nodes : [],
  }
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

export async function connectIntegration(
  name: string,
  secrets: Record<string, string>
): Promise<IntegrationConnectResponse> {
  const res = await fetch(`${API}/integrations/${name}/connect`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ secrets }),
  })
  if (!res.ok) {
    const data = await res.json().catch(() => ({}))
    throw new Error(data?.detail || data?.error || "failed to connect integration")
  }
  return res.json()
}

export async function disconnectIntegration(
  name: string
): Promise<IntegrationConnectResponse> {
  const res = await fetch(`${API}/integrations/${name}/disconnect`, { method: "POST" })
  if (!res.ok) throw new Error("failed to disconnect integration")
  return res.json()
}
