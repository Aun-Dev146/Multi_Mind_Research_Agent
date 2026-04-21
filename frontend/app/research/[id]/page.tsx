"use client";

import { useEffect } from "react";
import { useParams } from "next/navigation";
import { useSSE } from "@/lib/sse";
import AgentStatusPanel from "@/components/AgentStatusPanel";
import ReportViewer from "@/components/ReportViewer";

export default function ResearchPage() {
  const params = useParams();
  const reportId = params.id as string;
  const { events, isConnected, finalReport, error, connect } = useSSE();

  useEffect(() => {
    if (reportId) {
      connect(reportId);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [reportId]);

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Research Session</h1>
          <p className="text-sm text-muted-foreground mt-1">
            ID: {reportId}
          </p>
        </div>
        <div>
          {isConnected && (
            <span className="inline-flex items-center gap-2 rounded-full bg-green-50 border border-green-200 px-3 py-1 text-sm text-green-700">
              <span className="h-2 w-2 rounded-full bg-green-500 animate-pulse" />
              Live
            </span>
          )}
          {!isConnected && finalReport && (
            <span className="inline-flex items-center gap-2 rounded-full bg-brand-50 border border-brand-200 px-3 py-1 text-sm text-brand-700">
              ✅ Complete
            </span>
          )}
        </div>
      </div>

      {error && (
        <div className="rounded-lg bg-red-50 border border-red-200 p-4 text-sm text-red-700">
          <strong>Error:</strong> {error}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Agent status panel — sidebar */}
        <div className="lg:col-span-1">
          <AgentStatusPanel events={events} isConnected={isConnected} />
        </div>

        {/* Main content */}
        <div className="lg:col-span-2">
          {finalReport ? (
            <ReportViewer report={finalReport} reportId={reportId} />
          ) : (
            <div className="rounded-xl border bg-white shadow-sm p-12 text-center">
              {isConnected ? (
                <div className="space-y-4">
                  <div className="flex justify-center">
                    <div className="h-12 w-12 rounded-full border-4 border-brand-200 border-t-brand-600 animate-spin" />
                  </div>
                  <p className="text-muted-foreground">
                    Agents are working on your research...
                  </p>
                  <p className="text-xs text-muted-foreground">
                    This typically takes 30-90 seconds depending on depth.
                  </p>
                </div>
              ) : (
                <div className="space-y-4">
                  <p className="text-muted-foreground">
                    Connecting to research session...
                  </p>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
