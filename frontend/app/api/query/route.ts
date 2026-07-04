import { NextRequest } from "next/server"
import { forwardOptional } from "@/lib/backend"

export async function POST(request: NextRequest) {
  const body = await request.json()
  return forwardOptional("/api/query", {
    method: "POST",
    body: JSON.stringify(body),
  })
}
