"use client"

import Link from "next/link"
import { usePathname } from "next/navigation"
import { motion } from "framer-motion"
import { Waypoints, Plug, BrainCircuit, LogIn } from "lucide-react"
import { SignInButton, UserButton, useAuth } from "@clerk/nextjs"
import { cn } from "@/lib/utils"

const NAV = [
  { href: "/", label: "Graph", icon: Waypoints },
  { href: "/integrations", label: "Integrations", icon: Plug },
]

export function Navbar() {
  const pathname = usePathname()
  const { isLoaded, isSignedIn } = useAuth()

  return (
    <nav className="sticky top-0 z-50 w-full border-b border-white/5 bg-background/60 backdrop-blur-xl">
      <div className="mx-auto flex h-16 max-w-screen-2xl items-center gap-6 px-4 sm:px-6 lg:px-8">
        <Link href="/" className="group flex items-center gap-2.5">
          <span className="relative grid h-9 w-9 place-items-center rounded-xl bg-gradient-to-br from-brand-violet to-brand-indigo shadow-glow transition-transform group-hover:scale-105">
            <BrainCircuit className="h-5 w-5 text-white" strokeWidth={2.2} />
            <span className="absolute inset-0 rounded-xl ring-1 ring-inset ring-white/20" />
          </span>
          <span className="flex flex-col leading-none">
            <span className="text-[15px] font-semibold tracking-tight">
              Engram
            </span>
            <span className="text-[10px] font-medium uppercase tracking-[0.18em] text-muted-foreground">
              Project Memory
            </span>
          </span>
        </Link>

        <div className="ml-2 flex items-center gap-1 rounded-full border border-white/5 bg-white/[0.02] p-1">
          {NAV.map(({ href, label, icon: Icon }) => {
            const active = pathname === href
            return (
              <Link
                key={href}
                href={href}
                className={cn(
                  "relative flex items-center gap-2 rounded-full px-3.5 py-1.5 text-sm font-medium transition-colors",
                  active
                    ? "text-white"
                    : "text-muted-foreground hover:text-foreground"
                )}
              >
                {active && (
                  <motion.span
                    layoutId="nav-active"
                    className="absolute inset-0 -z-10 rounded-full bg-gradient-to-r from-brand-violet/25 to-brand-cyan/20 ring-1 ring-inset ring-white/10"
                    transition={{ type: "spring", stiffness: 400, damping: 32 }}
                  />
                )}
                <Icon className="h-4 w-4" />
                <span className="hidden sm:inline">{label}</span>
              </Link>
            )
          })}
        </div>

        <div className="ml-auto flex items-center gap-3">
          <span className="hidden items-center gap-1.5 rounded-full border border-white/5 bg-white/[0.02] px-3 py-1 text-xs text-muted-foreground md:flex">
            <span className="relative flex h-2 w-2">
              <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-emerald-400/70" />
              <span className="relative inline-flex h-2 w-2 rounded-full bg-emerald-400" />
            </span>
            Live
          </span>

          {!isLoaded ? (
            <span className="h-8 w-8 animate-pulse rounded-full bg-white/10" />
          ) : isSignedIn ? (
            <UserButton
              appearance={{ elements: { avatarBox: "h-8 w-8 ring-1 ring-white/15" } }}
            />
          ) : (
            <SignInButton mode="modal">
              <button className="flex items-center gap-1.5 rounded-full bg-gradient-to-r from-brand-violet to-brand-indigo px-3.5 py-1.5 text-sm font-semibold text-white shadow-glow transition-opacity hover:opacity-90">
                <LogIn className="h-4 w-4" />
                Sign in
              </button>
            </SignInButton>
          )}
        </div>
      </div>
    </nav>
  )
}
