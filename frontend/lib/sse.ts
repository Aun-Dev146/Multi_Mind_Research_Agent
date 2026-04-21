"use client";

import { useCallback, useRef, useState } from "react";
import { API_URL } from "./utils";

export interface AgentEvent {
  event: string;
  agent?: string;
  status?: string;
  report_id?: string;
  final_report?: string;
  message?: string;
  data?: Record<string, unknown>;
}

export function useSSE() {
  const [events, setEvents] = useState<AgentEvent[]>([]);
  const [isConnected, setIsConnected] = useState(false);
  const [finalReport, setFinalReport] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const sourceRef = useRef<EventSource | null>(null);

  const connect = useCallback((reportId: string) => {
    // Reset state
    setEvents([]);
    setFinalReport(null);
    setError(null);

    const url = `${API_URL}/research/stream/${reportId}`;
    const source = new EventSource(url);
    sourceRef.current = source;
    setIsConnected(true);

    const handleEvent = (e: MessageEvent) => {
      try {
        const data: AgentEvent = JSON.parse(e.data);

        setEvents((prev) => [...prev, data]);

        if (data.event === "complete" && data.final_report) {
          setFinalReport(data.final_report);
        }

        if (data.event === "error") {
          setError(data.message || "An error occurred");
        }

        if (data.event === "done" || data.event === "complete") {
          source.close();
          setIsConnected(false);
        }
      } catch {
        // Ignore non-JSON events
      }
    };

    source.addEventListener("started", handleEvent);
    source.addEventListener("agent_status", handleEvent);
    source.addEventListener("complete", handleEvent);
    source.addEventListener("error", handleEvent);
    source.addEventListener("done", handleEvent);

    source.onerror = () => {
      setIsConnected(false);
      source.close();
    };
  }, []);

  const disconnect = useCallback(() => {
    sourceRef.current?.close();
    setIsConnected(false);
  }, []);

  return { events, isConnected, finalReport, error, connect, disconnect };
}
