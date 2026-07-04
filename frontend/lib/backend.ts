import { NextResponse } from "next/server"
import { auth } from "@clerk/nextjs/server"

const BACKEND_URL = process.env.BACKEND_URL || "http://localhost:8000"

/**
 * Proxy a state-changing request to the FastAPI backend on behalf of the
 * signed-in user. Requires a Clerk session; forwards that session's short-lived
 * JWT as a Bearer token, which the backend verifies against Clerk's JWKS.
 *
 * Returns a 401 (without touching the backend) when the caller isn't signed in.
 */
export async function forwardAuthed(path: string, init?: RequestInit): Promise<Response> {
  const { userId, getToken } = await auth()
  if (!userId) {
    return NextResponse.json({ error: "Sign in required" }, { status: 401 })
  }

  const token = await getToken()
  if (!token) {
    return NextResponse.json({ error: "Sign in required" }, { status: 401 })
  }

  try {
    const res = await fetch(`${BACKEND_URL}${path}`, {
      ...init,
      cache: "no-store",
      headers: {
        "Content-Type": "application/json",
        ...(init?.headers ?? {}),
        Authorization: `Bearer ${token}`,
      },
    })

    // Pass the backend's status and JSON body straight through so callers see
    // real detail (e.g. 404 for an unknown integration).
    const data = await res.json().catch(() => ({}))
    return NextResponse.json(data, { status: res.status })
  } catch (error) {
    console.error(`Proxy error for ${path}:`, error)
    return NextResponse.json({ error: "Request failed" }, { status: 500 })
  }
}
