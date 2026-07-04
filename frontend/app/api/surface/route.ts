import { forwardAuthed } from "@/lib/backend"

export async function POST() {
  return forwardAuthed("/api/surface", { method: "POST" })
}
