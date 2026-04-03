import React from "react";

function ReportMetric({ label, value }) {
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
      <p className="text-xs uppercase tracking-wide text-slate-500">{label}</p>
      <p className="mt-2 text-2xl font-semibold text-slate-900">{value}</p>
    </div>
  );
}

function SkillGapCard({ label, text }) {
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
      <p className="text-sm font-semibold capitalize text-slate-900">{label}</p>
      <p className="mt-2 text-sm leading-6 text-slate-600">{text}</p>
    </div>
  );
}

function ReportView({ report }) {
  if (!report) return null;

  const skillGap = report.skill_gap || {};
  return (
    <div className="space-y-6">
      <div className="rounded-2xl bg-gradient-to-r from-indigo-600 to-sky-500 p-8 text-white shadow-lg">
        <p className="text-sm uppercase tracking-wide text-indigo-100">Overall Score</p>
        <p className="mt-2 text-5xl font-bold">{report.overall_score}</p>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <ReportMetric label="Average Clarity" value={report.average_clarity} />
        <ReportMetric label="Average Fluency" value={report.average_fluency} />
        <ReportMetric label="Average Relevance" value={report.average_relevance} />
        <ReportMetric label="Average Confidence" value={report.average_confidence} />
      </div>

      <div>
        <h3 className="mb-3 text-lg font-semibold text-slate-900">Skill Gap Analysis</h3>
        <div className="grid gap-4 md:grid-cols-2">
          {Object.entries(skillGap).map(([key, value]) => (
            <SkillGapCard key={key} label={key} text={value} />
          ))}
        </div>
      </div>
    </div>
  );
}

export default ReportView;
