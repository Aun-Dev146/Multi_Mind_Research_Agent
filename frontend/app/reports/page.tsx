"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { API_URL } from "@/lib/utils";

interface ReportItem {
  id: string;
  query: string;
  created_at: string;
  metadata: Record<string, string>;
}

export default function ReportsPage() {
  const [reports, setReports] = useState<ReportItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch(`${API_URL}/reports/`)
      .then((r) => r.json())
      .then((data) => setReports(data))
      .catch(() => setReports([]))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="max-w-3xl mx-auto">
      <h1 className="text-2xl font-bold mb-6">Report History</h1>

      {loading ? (
        <div className="text-center py-12 text-muted-foreground">
          Loading reports...
        </div>
      ) : reports.length === 0 ? (
        <div className="rounded-xl border bg-white shadow-sm p-12 text-center">
          <p className="text-muted-foreground mb-4">
            No reports yet. Start your first research!
          </p>
          <Link
            href="/"
            className="inline-flex items-center rounded-lg bg-brand-600 px-4 py-2 text-white text-sm font-medium hover:bg-brand-700 transition-colors"
          >
            🚀 New Research
          </Link>
        </div>
      ) : (
        <div className="space-y-3">
          {reports.map((report) => (
            <Link
              key={report.id}
              href={`/research/${report.id}`}
              className="block rounded-xl border bg-white p-4 shadow-sm hover:shadow-md hover:border-brand-300 transition-all"
            >
              <div className="flex items-start justify-between">
                <div className="min-w-0 flex-1">
                  <p className="font-medium text-sm truncate">
                    {report.query}
                  </p>
                  <div className="flex items-center gap-3 mt-2">
                    <span className="text-xs text-muted-foreground">
                      {new Date(report.created_at).toLocaleDateString()}
                    </span>
                    {report.metadata?.depth && (
                      <span className="text-xs rounded-full bg-brand-50 text-brand-700 px-2 py-0.5 border border-brand-200">
                        {report.metadata.depth}
                      </span>
                    )}
                  </div>
                </div>
                <span className="text-muted-foreground text-xs">→</span>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
