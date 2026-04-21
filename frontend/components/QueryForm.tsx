"use client";

import { useState } from "react";
import { cn } from "@/lib/utils";

interface QueryFormProps {
  onSubmit: (data: {
    query: string;
    depth: string;
    output_format: string;
    domain_constraints: string[];
  }) => void;
  isLoading: boolean;
}

export default function QueryForm({ onSubmit, isLoading }: QueryFormProps) {
  const [query, setQuery] = useState("");
  const [depth, setDepth] = useState("quick");
  const [format, setFormat] = useState("pdf");
  const [domain, setDomain] = useState("");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;
    onSubmit({
      query: query.trim(),
      depth,
      output_format: format,
      domain_constraints: domain
        .split(",")
        .map((d) => d.trim())
        .filter(Boolean),
    });
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      {/* Query input */}
      <div>
        <label
          htmlFor="query"
          className="block text-sm font-medium text-foreground mb-2"
        >
          Research Question
        </label>
        <textarea
          id="query"
          rows={3}
          className="w-full rounded-lg border border-border bg-white px-4 py-3 text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-brand-500 focus:border-transparent resize-none"
          placeholder="e.g., What are the latest breakthroughs in quantum computing and their potential impact on cryptography?"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          maxLength={2000}
          required
        />
        <p className="mt-1 text-xs text-muted-foreground">
          {query.length}/2000 characters
        </p>
      </div>

      {/* Options row */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        {/* Depth */}
        <div>
          <label className="block text-sm font-medium mb-2">
            Report Depth
          </label>
          <div className="flex gap-2">
            {["quick", "detailed"].map((d) => (
              <button
                key={d}
                type="button"
                onClick={() => setDepth(d)}
                className={cn(
                  "flex-1 rounded-lg border px-3 py-2 text-sm capitalize transition-all",
                  depth === d
                    ? "border-brand-500 bg-brand-50 text-brand-700 font-medium"
                    : "border-border hover:border-brand-300"
                )}
              >
                {d === "quick" ? "⚡ Quick" : "📊 Detailed"}
              </button>
            ))}
          </div>
        </div>

        {/* Format */}
        <div>
          <label className="block text-sm font-medium mb-2">
            Output Format
          </label>
          <div className="flex gap-2">
            {["pdf", "markdown"].map((f) => (
              <button
                key={f}
                type="button"
                onClick={() => setFormat(f)}
                className={cn(
                  "flex-1 rounded-lg border px-3 py-2 text-sm capitalize transition-all",
                  format === f
                    ? "border-brand-500 bg-brand-50 text-brand-700 font-medium"
                    : "border-border hover:border-brand-300"
                )}
              >
                {f === "pdf" ? "📄 PDF" : "📝 Markdown"}
              </button>
            ))}
          </div>
        </div>

        {/* Domain constraints */}
        <div>
          <label
            htmlFor="domain"
            className="block text-sm font-medium mb-2"
          >
            Domain Filter{" "}
            <span className="text-muted-foreground font-normal">
              (optional)
            </span>
          </label>
          <input
            id="domain"
            type="text"
            className="w-full rounded-lg border border-border bg-white px-3 py-2 text-sm placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-brand-500"
            placeholder="e.g., medicine, AI"
            value={domain}
            onChange={(e) => setDomain(e.target.value)}
          />
        </div>
      </div>

      {/* Submit */}
      <button
        type="submit"
        disabled={isLoading || !query.trim()}
        className={cn(
          "w-full rounded-lg px-6 py-3 text-white font-medium transition-all",
          isLoading || !query.trim()
            ? "bg-brand-300 cursor-not-allowed"
            : "bg-brand-600 hover:bg-brand-700 shadow-lg shadow-brand-600/25 hover:shadow-brand-600/40"
        )}
      >
        {isLoading ? (
          <span className="flex items-center justify-center gap-2">
            <svg
              className="animate-spin h-5 w-5"
              xmlns="http://www.w3.org/2000/svg"
              fill="none"
              viewBox="0 0 24 24"
            >
              <circle
                className="opacity-25"
                cx="12"
                cy="12"
                r="10"
                stroke="currentColor"
                strokeWidth="4"
              />
              <path
                className="opacity-75"
                fill="currentColor"
                d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"
              />
            </svg>
            Researching...
          </span>
        ) : (
          "🚀 Start Research"
        )}
      </button>
    </form>
  );
}
