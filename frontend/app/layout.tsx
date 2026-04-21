import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ResearchMind AI — Multi-Agent Research Platform",
  description:
    "Autonomous multi-agent system that researches any topic, self-critiques, and delivers a cited report.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100">
        <header className="sticky top-0 z-50 border-b bg-white/80 backdrop-blur-md">
          <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-4">
            <a href="/" className="flex items-center gap-2 font-bold text-lg">
              <span className="text-2xl">🧠</span>
              <span className="bg-gradient-to-r from-brand-700 to-brand-500 bg-clip-text text-transparent">
                ResearchMind AI
              </span>
            </a>
            <nav className="flex gap-4 text-sm">
              <a
                href="/"
                className="text-muted-foreground hover:text-foreground transition-colors"
              >
                New Research
              </a>
              <a
                href="/reports"
                className="text-muted-foreground hover:text-foreground transition-colors"
              >
                Reports
              </a>
            </nav>
          </div>
        </header>
        <main className="mx-auto max-w-6xl px-4 py-8">{children}</main>
      </body>
    </html>
  );
}
