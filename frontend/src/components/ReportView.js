import React from "react";

function ReportMetric({ label, value }) {
  return (
    <div className="rounded border border-white/5 bg-black/40 p-4 font-mono shadow-sm transition hover:shadow-md hover:border-indigo-500/30">
      <p className="text-[10px] uppercase tracking-widest text-slate-500">// {label}</p>
      <p className="mt-2 text-2xl font-bold tabular-nums tracking-tight text-white">{value}</p>
    </div>
  );
}

function SkillGapCard({ label, text }) {
  return (
    <div className="rounded border border-white/5 bg-white/5 p-4 font-mono shadow-sm">
      <p className="text-xs font-bold uppercase tracking-widest text-indigo-400">{">>"} {label}</p>
      <p className="mt-2 text-sm leading-6 text-slate-300">{text}</p>
    </div>
  );
}

function BulletList({ title, items, variant = "slate" }) {
  const list = Array.isArray(items) ? items.filter(Boolean) : [];
  if (list.length === 0) return null;

  const styles =
    variant === "emerald"
      ? "border-emerald-500/20 bg-emerald-500/5 text-slate-300"
      : variant === "rose"
        ? "border-rose-500/20 bg-rose-500/5 text-slate-300"
        : "border-white/5 bg-black/40 text-slate-300";

  const labelColor = 
    variant === "emerald" ? "text-emerald-400" :
    variant === "rose" ? "text-rose-400" : "text-slate-500";

  return (
    <div className={`rounded border p-5 font-mono shadow-sm ${styles}`}>
      <h3 className={`text-[10px] font-bold uppercase tracking-widest ${labelColor}`}>{variant === "emerald" ? "+" : variant === "rose" ? "!" : ""} {title}</h3>
      <ul className="mt-3 list-inside list-disc space-y-2 text-xs leading-relaxed">
        {list.map((line, i) => (
          <li key={i}>{line}</li>
        ))}
      </ul>
    </div>
  );
}

function ReportView({ report }) {
  if (!report) return null;

  const skillGap = report.skill_gap || {};

  const strengthArea =
    report.strength_area ??
    report.strength_summary ??
    (typeof report.strengths === "string" ? report.strengths : null);

  const weaknessArea =
    report.weakness_area ??
    report.weak_area ??
    (typeof report.weaknesses === "string" ? report.weaknesses : null);

  const strengthList = Array.isArray(report.strengths) ? report.strengths : null;
  const weaknessList = Array.isArray(report.weaknesses) ? report.weaknesses : null;

  return (
    <div className="space-y-8 animate-fade-in-up font-mono">
      <div className="rounded border border-indigo-500/30 bg-[#0a0f1c] p-8 text-white shadow-[0_0_20px_rgba(79,70,229,0.15)] relative overflow-hidden">
        <div className="absolute top-0 right-0 w-64 h-64 bg-indigo-500/10 rounded-full blur-3xl -mr-10 -mt-10 pointer-events-none"></div>
        <p className="text-[10px] font-bold uppercase tracking-widest text-indigo-400">// FINAL EVALUATION MATRIX</p>
        <p className="mt-2 text-6xl font-bold tabular-nums tracking-tight text-white">{report.overall_score}</p>
        <p className="mt-4 max-w-xl text-xs leading-relaxed text-slate-400">
          Aggregated algorithmic inference parsing across logic clarity, semantic fluency, prompt relevance, and acoustic confidence.
        </p>
      </div>

      <div>
        <h2 className="mb-4 text-[10px] font-bold uppercase tracking-widest text-slate-500">{">>"} DATASET AVERAGES</h2>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <ReportMetric label="Avg_Clarity" value={report.average_clarity} />
          <ReportMetric label="Avg_Fluency" value={report.average_fluency} />
          <ReportMetric label="Avg_Relevance" value={report.average_relevance} />
          <ReportMetric label="Avg_Confidence" value={report.average_confidence} />
        </div>
      </div>

      {(strengthArea || weaknessArea) && (
        <div className="grid gap-4 md:grid-cols-2">
          {strengthArea && (
            <div className="rounded border border-emerald-500/20 bg-emerald-500/5 p-6 shadow-sm">
              <h3 className="text-[10px] font-bold uppercase tracking-widest text-emerald-400">+ Core Strength Matrix</h3>
              <p className="mt-3 text-xs leading-relaxed text-slate-300">{strengthArea}</p>
            </div>
          )}
          {weaknessArea && (
            <div className="rounded border border-rose-500/20 bg-rose-500/5 p-6 shadow-sm">
              <h3 className="text-[10px] font-bold uppercase tracking-widest text-rose-400">! Critical Vulnerability</h3>
              <p className="mt-3 text-xs leading-relaxed text-slate-300">{weaknessArea}</p>
            </div>
          )}
        </div>
      )}

      {(strengthList || weaknessList) && (
        <div className="grid gap-4 md:grid-cols-2">
          <BulletList title="Verified Logic" items={strengthList} variant="emerald" />
          <BulletList title="Logic Drifts" items={weaknessList} variant="rose" />
        </div>
      )}

      {Object.keys(skillGap).length > 0 && (
        <div>
          <h3 className="mb-4 text-[10px] font-bold uppercase tracking-widest text-slate-500">{">>"} PATTERN RECOGNITION GAP</h3>
          <div className="grid gap-4 md:grid-cols-2">
            {Object.entries(skillGap).map(([key, value]) => (
              <SkillGapCard key={key} label={key} text={value} />
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default ReportView;
