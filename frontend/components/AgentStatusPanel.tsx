"use client";

import { cn } from "@/lib/utils";
import type { AgentEvent } from "@/lib/sse";

const AGENT_META: Record<
  string,
  { icon: string; label: string; color: string }
> = {
  orchestrator: {
    icon: "🧭",
    label: "Orchestrator",
    color: "text-purple-600 bg-purple-50 border-purple-200",
  },
  web_search: {
    icon: "🔍",
    label: "Web Search",
    color: "text-blue-600 bg-blue-50 border-blue-200",
  },
  doc_analyst: {
    icon: "📄",
    label: "Document Analyst",
    color: "text-amber-600 bg-amber-50 border-amber-200",
  },
  synthesizer: {
    icon: "🧠",
    label: "Synthesizer",
    color: "text-emerald-600 bg-emerald-50 border-emerald-200",
  },
  writer: {
    icon: "✍️",
    label: "Writer",
    color: "text-indigo-600 bg-indigo-50 border-indigo-200",
  },
  critic: {
    icon: "🔎",
    label: "Critic",
    color: "text-rose-600 bg-rose-50 border-rose-200",
  },
};

interface AgentStatusPanelProps {
  events: AgentEvent[];
  isConnected: boolean;
}

export default function AgentStatusPanel({
  events,
  isConnected,
}: AgentStatusPanelProps) {
  const statusEvents = events.filter((e) => e.event === "agent_status");

  return (
    <div className="rounded-xl border bg-white shadow-sm">
      <div className="flex items-center justify-between border-b px-4 py-3">
        <h3 className="font-semibold text-sm">Agent Activity</h3>
        <div className="flex items-center gap-2">
          <div
            className={cn(
              "h-2 w-2 rounded-full",
              isConnected ? "bg-green-500 animate-pulse" : "bg-gray-300"
            )}
          />
          <span className="text-xs text-muted-foreground">
            {isConnected ? "Live" : "Idle"}
          </span>
        </div>
      </div>

      <div className="max-h-80 overflow-y-auto p-4 space-y-2">
        {statusEvents.length === 0 ? (
          <p className="text-sm text-muted-foreground text-center py-8">
            Agent activity will appear here once research starts.
          </p>
        ) : (
          statusEvents.map((evt, i) => {
            const meta = AGENT_META[evt.agent || ""] || {
              icon: "⚙️",
              label: evt.agent || "Agent",
              color: "text-gray-600 bg-gray-50 border-gray-200",
            };
            return (
              <div
                key={i}
                className={cn(
                  "flex items-start gap-3 rounded-lg border p-3 agent-status-enter",
                  meta.color
                )}
              >
                <span className="text-lg mt-0.5">{meta.icon}</span>
                <div className="min-w-0 flex-1">
                  <p className="text-sm font-medium">{meta.label}</p>
                  <p className="text-xs opacity-80 mt-0.5">{evt.status}</p>
                </div>
                {i === statusEvents.length - 1 && isConnected && (
                  <div className="mt-1">
                    <div className="h-2 w-2 rounded-full bg-current animate-pulse" />
                  </div>
                )}
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}
