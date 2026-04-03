import React from "react";
import { Link, useLocation } from "react-router-dom";
import Navbar from "../components/Navbar";
import ReportView from "../components/ReportView";

function Report() {
  const location = useLocation();
  const report = location.state?.report;

  return (
    <div className="min-h-screen bg-slate-50">
      <Navbar />
      <main className="mx-auto w-full max-w-6xl px-6 py-8">
        <h1 className="text-2xl font-bold text-slate-900 md:text-3xl">Final Interview Report</h1>
        <p className="mt-2 text-slate-600">
          Review your interview performance and skill-gap insights.
        </p>

        <div className="mt-6">
          {report ? (
            <ReportView report={report} />
          ) : (
            <div className="rounded-2xl border border-slate-200 bg-white p-8 shadow-sm">
              <p className="text-slate-600">
                No report found yet. Complete a practice interview to generate your report.
              </p>
              <Link
                to="/practice"
                className="mt-4 inline-block rounded-lg bg-slate-900 px-4 py-2 text-sm font-medium text-white transition hover:bg-slate-700"
              >
                Start Practice
              </Link>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}

export default Report;