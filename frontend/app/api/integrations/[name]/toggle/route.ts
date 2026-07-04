import { NextResponse } from "next/server"
import { forwardAuthed } from "@/lib/backend"

// Only allow known integration slugs (letters, digits, underscore).
const NAME_PATTERN = /^[a-z0-9_]+$/

export async function POST(
  _request: Request,
  { params }: { params: Promise<{ name: string }> }
) {
  const { name } = await params

  if (!NAME_PATTERN.test(name)) {
    return NextResponse.json({ error: "Invalid integration name" }, { status: 400 })
  }

  return forwardAuthed(`/api/integrations/${encodeURIComponent(name)}/toggle`, {
    method: "POST",
  })
}
