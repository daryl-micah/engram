import { forwardOptional } from "@/lib/backend"

export async function GET() {
  return forwardOptional("/api/integrations")
}
