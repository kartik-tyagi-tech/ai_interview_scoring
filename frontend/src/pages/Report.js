import React from "react";
import { Link, useLocation } from "react-router-dom";
import Navbar from "../components/Navbar";
import ReportView from "../components/ReportView";
import InterviewCard from "../components/InterviewCard";

function Report() {
  const location = useLocation();
  const report = location.state?.report;
  const history = location.state?.history || [];

  return (
    <div className="min-h-screen bg-[#030712] font-mono">
      <Navbar />
      <main className="mx-auto w-full max-w-6xl px-6 py-8">
        <h1 className="text-2xl font-bold tracking-tight text-white md:text-3xl">Final Diagnostics Report</h1>
        <p className="mt-2 text-sm text-slate-400">
          Review compiled algorithmic drift and telemetry feedback.
        </p>

        <div className="mt-8 flex flex-col gap-12">
          {report ? (
            <>
              <div className="animate-fade-in-up">
                <ReportView report={report} />
              </div>
              
              {history.length > 0 && (
                <div className="animate-fade-in-up space-y-6">
                  <h2 className="text-sm font-bold tracking-widest uppercase text-indigo-400 border-b border-white/10 pb-3">Raw Q&A Execution Log</h2>
                  <div className="space-y-6">
                    {history.map((item, index) => (
                      <InterviewCard key={index} item={item} index={index} />
                    ))}
                  </div>
                </div>
              )}
            </>
          ) : (
            <div className="rounded border border-white/10 bg-black/50 p-8 shadow-sm">
              <p className="text-sm text-slate-400">
                [ Null output sequence. Run an environment array to generate matrices. ]
              </p>
              <Link
                to="/setup"
                className="mt-4 inline-block bg-indigo-600 px-6 py-3 text-xs font-bold uppercase tracking-widest text-white transition hover:bg-indigo-500"
              >
                Initialize
              </Link>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}

export default Report;