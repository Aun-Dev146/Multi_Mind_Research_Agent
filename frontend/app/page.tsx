"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import QueryForm from "@/components/QueryForm";
import { API_URL } from "@/lib/utils";

export default function HomePage() {
  const router = useRouter();
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (data: {
    query: string;
    depth: string;
    output_format: string;
    domain_constraints: string[];
  }) => {
    setIsLoading(true);
    setError(null);

    try {
      const res = await fetch(`${API_URL}/research/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
      });

      if (!res.ok) {
        const body = await res.json().catch(() => ({}));
        throw new Error(body.detail || `Request failed (${res.status})`);
      }

      const { report_id } = await res.json();
      router.push(`/research/${report_id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong");
      setIsLoading(false);
    }
  };

  return (
    <div className="flex flex-col items-center">
      {/* Hero */}
      <div className="text-center max-w-2xl mb-10">
        <h1 className="text-4xl font-bold tracking-tight mb-4">
          <span className="bg-gradient-to-r from-brand-700 to-brand-500 bg-clip-text text-transparent">
            AI-Powered Research
          </span>
          <br />
          in Seconds, Not Hours
        </h1>
        <p className="text-muted-foreground text-lg">
          Enter any research question. Our 6 specialized AI agents will search,
          analyze, synthesize, write, and critique a professional report — fully
          autonomous.
        </p>
      </div>

      {/* Form card */}
      <div className="w-full max-w-2xl rounded-2xl border bg-white p-6 shadow-lg">
        <QueryForm onSubmit={handleSubmit} isLoading={isLoading} />

        {error && (
          <div className="mt-4 rounded-lg bg-red-50 border border-red-200 p-3 text-sm text-red-700">
            {error}
          </div>
        )}
      </div>

      {/* Features */}
      <div className="mt-16 grid grid-cols-1 sm:grid-cols-3 gap-6 max-w-4xl w-full">
        {[
          {
            icon: "🧭",
            title: "Multi-Agent Pipeline",
            desc: "6 specialized agents work in parallel using LangGraph orchestration.",
          },
          {
            icon: "🔎",
            title: "Self-Correcting",
            desc: "Built-in Critic agent reviews and revises the report up to 2x.",
          },
          {
            icon: "📄",
            title: "Cited Reports",
            desc: "Every claim is backed by sources. Download as PDF or Markdown.",
          },
        ].map((f) => (
          <div
            key={f.title}
            className="rounded-xl border bg-white p-5 shadow-sm"
          >
            <span className="text-2xl">{f.icon}</span>
            <h3 className="font-semibold mt-3 mb-1">{f.title}</h3>
            <p className="text-sm text-muted-foreground">{f.desc}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
