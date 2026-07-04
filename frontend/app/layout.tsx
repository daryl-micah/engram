import type { Metadata } from "next"
import { Inter } from "next/font/google"
import { ClerkProvider } from "@clerk/nextjs"
import "./globals.css"
import { Navbar } from "@/components/Navbar"
import { Toaster } from "@/components/ui/sonner"

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-inter",
  display: "swap",
})

export const metadata: Metadata = {
  title: "Engram — Memory That Never Forgets",
  description:
    "Engram automatically harvests, connects, and surfaces the memory of your project as a living knowledge graph.",
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <ClerkProvider
      appearance={{
        variables: {
          colorPrimary: "#7c6cff",
          colorBackground: "#0f1117",
          borderRadius: "0.6rem",
        },
      }}
    >
      <html lang="en" className={`${inter.variable} dark`}>
        <body className="min-h-screen flex flex-col antialiased">
          <div className="aurora-bg" aria-hidden />
          <Navbar />
          <main className="flex-1 px-4 sm:px-6 lg:px-8 py-5">{children}</main>
          <Toaster />
        </body>
      </html>
    </ClerkProvider>
  )
}
