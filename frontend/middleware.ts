import { clerkMiddleware } from "@clerk/nextjs/server"

// Runs Clerk on every request so `auth()` is available in Server Components and
// route handlers. Enforcement of write endpoints happens inside the individual
// BFF route handlers (see app/api/**/route.ts) — the app itself stays viewable
// without signing in.
export default clerkMiddleware()

export const config = {
  matcher: [
    // Skip Next internals and static files, unless found in search params
    "/((?!_next|[^?]*\\.(?:html?|css|js(?!on)|jpe?g|webp|png|gif|svg|ttf|woff2?|ico|csv|docx?|xlsx?|zip|webmanifest)).*)",
    // Always run for API routes
    "/(api|trpc)(.*)",
  ],
}
