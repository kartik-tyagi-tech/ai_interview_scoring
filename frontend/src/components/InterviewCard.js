import React from "react";

function formatScore(value) {
  if (typeof value !== "number" || Number.isNaN(value)) return "—";
  return value.toFixed(2);
}

function ScoreBar({ label, value, accent = "indigo" }) {
  const pct = typeof value === "number" ? Math.min(100, Math.max(0, (value / 5) * 100)) : 0;
  const barClass =
    accent === "emerald"
      ? "bg-emerald-400 shadow-[0_0_8px_rgba(52,211,153,0.5)]"
      : accent === "amber"
        ? "bg-amber-400 shadow-[0_0_8px_rgba(251,191,36,0.5)]"
        : "bg-indigo-500 shadow-[0_0_8px_rgba(99,102,241,0.5)]";

  return (
    <div className="rounded border border-white/5 bg-black/40 p-4">
      <div className="flex items-center justify-between gap-2">
        <span className="text-xs font-mono text-slate-400 uppercase tracking-wider">{label}</span>
        <span className="text-sm font-mono text-white">{formatScore(value)}</span>
      </div>
      <div className="mt-2 h-1 overflow-hidden rounded bg-white/10">
        <div
          className={`h-full transition-all duration-500 ease-out ${barClass}`}
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  );
}

function InterviewCard({ item, index }) {
  const feedback = Array.isArray(item.feedback) ? item.feedback : [];
  const strengths = Array.isArray(item.strengths) ? item.strengths : [];

  return (
    <article
      className="animate-fade-in-up mb-6 overflow-hidden rounded border border-white/10 bg-[#0a0f1c] shadow-lg"
      style={{ animationDelay: `${Math.min(index, 5) * 60}ms` }}
    >
      <div className="border-b border-white/10 bg-black/50 px-5 py-4 font-mono text-sm shadow-inner md:px-6">
        <div className="flex flex-wrap items-center gap-2">
          <span className="inline-flex items-center px-2 py-0.5 border border-indigo-500/30 text-xs text-indigo-400 bg-indigo-500/10">
            [ QUERY {index + 1} ]
          </span>
        </div>
        <p className="mt-3 leading-relaxed text-slate-200"># {item.question}</p>
      </div>

      <div className="space-y-5 p-5 md:p-6">
        <div className="rounded border border-white/5 bg-white/5 px-4 py-4 font-mono">
          <p className="text-[10px] uppercase tracking-widest text-slate-500 mb-2">// TRANSCRIPT RECORDED</p>
          <p className="text-sm leading-relaxed text-emerald-400">
             {">"} {item.transcript || "WARNING: Null audio vector detected"}
          </p>
        </div>

        <div>
          <p className="mb-3 text-[10px] font-mono uppercase tracking-widest text-slate-500">// ALGORITHMIC TELEMETRY</p>
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            <ScoreBar label="Clarity" value={item.clarity} />
            <ScoreBar label="Fluency" value={item.fluency} />
            <ScoreBar label="Relevance" value={item.relevance} />
            <ScoreBar label="Confidence" value={item.confidence} />
            <div className="sm:col-span-2 lg:col-span-1">
              <ScoreBar label="Final_Eval" value={item.final_score} accent="emerald" />
            </div>
          </div>
        </div>

        {feedback.length > 0 && (
          <div className="rounded border border-rose-500/20 bg-rose-500/5 px-4 py-4 font-mono">
            <p className="text-[10px] tracking-widest text-rose-400 uppercase">! Critical Drifts</p>
            <ul className="mt-2 list-inside list-disc space-y-1.5 text-xs leading-relaxed text-slate-300">
              {feedback.map((line, i) => (
                <li key={i}>{line}</li>
              ))}
            </ul>
          </div>
        )}

        {strengths.length > 0 && (
          <div className="rounded border border-emerald-500/20 bg-emerald-500/5 px-4 py-4 font-mono">
            <p className="text-[10px] tracking-widest text-emerald-400 uppercase">+ Verified Matrices</p>
            <ul className="mt-2 list-inside list-disc space-y-1.5 text-xs leading-relaxed text-slate-300">
              {strengths.map((line, i) => (
                <li key={i}>{line}</li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </article>
  );
}

export default InterviewCard;
