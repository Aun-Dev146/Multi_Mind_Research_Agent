"use client";

import ReactMarkdown from "react-markdown";

interface ReportViewerProps {
  report: string;
  reportId?: string;
}

export default function ReportViewer({ report, reportId }: ReportViewerProps) {
  const handleCopyMarkdown = () => {
    navigator.clipboard.writeText(report);
  };

  const handleDownloadMarkdown = () => {
    const blob = new Blob([report], { type: "text/markdown" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `research-report-${reportId || "draft"}.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="rounded-xl border bg-white shadow-sm">
      {/* Toolbar */}
      <div className="flex items-center justify-between border-b px-4 py-3">
        <h3 className="font-semibold text-sm">Research Report</h3>
        <div className="flex gap-2">
          <button
            onClick={handleCopyMarkdown}
            className="rounded-md border px-3 py-1.5 text-xs hover:bg-gray-50 transition-colors"
          >
            📋 Copy
          </button>
          <button
            onClick={handleDownloadMarkdown}
            className="rounded-md border px-3 py-1.5 text-xs hover:bg-gray-50 transition-colors"
          >
            ⬇️ Download .md
          </button>
          {reportId && (
            <button
              onClick={() => {
                navigator.clipboard.writeText(
                  `${window.location.origin}/research/${reportId}`
                );
              }}
              className="rounded-md border px-3 py-1.5 text-xs hover:bg-gray-50 transition-colors"
            >
              🔗 Share Link
            </button>
          )}
        </div>
      </div>

      {/* Report content */}
      <div className="p-6 report-content prose prose-sm max-w-none">
        <ReactMarkdown>{report}</ReactMarkdown>
      </div>
    </div>
  );
}
