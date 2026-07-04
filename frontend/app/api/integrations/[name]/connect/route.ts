import { NextResponse } from "next/server"
import { forwardAuthed } from "@/lib/backend"

const NAME_PATTERN = /^[a-z0-9_]+$/

export async function POST(
  request: Request,
  { params }: { params: Promise<{ name: string }> }
) {
  const { name } = await params
  if (!NAME_PATTERN.test(name)) {
    return NextResponse.json({ error: "Invalid integration name" }, { status: 400 })
  }
  const body = await request.json().catch(() => ({}))
  return forwardAuthed(`/api/integrations/${encodeURIComponent(name)}/connect`, {
    method: "POST",
    body: JSON.stringify(body),
  })
}
