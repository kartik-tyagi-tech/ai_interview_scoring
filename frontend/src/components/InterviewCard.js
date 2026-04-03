import React from "react";

function ScorePill({ label, value, strong = false }) {
  return (
    <div className={`rounded-lg border px-3 py-2 text-sm ${strong ? "border-indigo-200 bg-indigo-50 text-indigo-900" : "border-slate-200 bg-slate-50 text-slate-700"}`}>
      <span className="font-medium">{label}:</span>{" "}
      <span>{typeof value === "number" ? value.toFixed(2) : "--"}</span>
    </div>
  );
}

function InterviewCard({ item, index }) {
  return (
    <article className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <h4 className="text-base font-semibold text-slate-900">Question {index + 1}</h4>
      <p className="mt-3 text-sm font-medium text-slate-700">Q: {item.question}</p>
      <p className="mt-3 text-sm leading-6 text-slate-600">
        <span className="font-medium text-slate-700">Transcript:</span>{" "}
        {item.transcript || "No speech detected"}
      </p>
      <div className="mt-4 grid grid-cols-2 gap-3 md:grid-cols-3">
        <ScorePill label="Clarity" value={item.clarity} />
        <ScorePill label="Fluency" value={item.fluency} />
        <ScorePill label="Relevance" value={item.relevance} />
        <ScorePill label="Confidence" value={item.confidence} />
        <ScorePill label="Final Score" value={item.final_score} strong />
      </div>
    </article>
  );
}

export default InterviewCard;
