import React from "react";

function Hero({ onStartPractice, onViewDemo }) {
  return (
    <section className="mx-auto w-full max-w-6xl px-6 py-16 text-center md:py-24">
      <div className="inline-block px-3 py-1 mb-6 border border-white/10 rounded-full bg-white/5 text-xs font-mono text-indigo-400">
         v2.0 // Cross-Encoder Active
      </div>
      <h1 className="mx-auto max-w-4xl text-4xl font-bold tracking-tight text-white md:text-5xl lg:text-6xl">
        Algorithmic Interview Telemetry
      </h1>
      <p className="mx-auto mt-6 max-w-2xl text-lg text-slate-400">
        Execute full-stack technical mocks with real-time acoustic parsing and XGBoost semantic grading frameworks.
      </p>

      <div className="mt-10 flex flex-col items-center justify-center gap-4 sm:flex-row">
        <button
          onClick={onStartPractice}
          className="relative overflow-hidden rounded bg-indigo-600 px-8 py-3 text-sm font-medium text-white transition hover:bg-indigo-500 hover:shadow-[0_0_15px_rgba(79,70,229,0.5)] focus:outline-none"
        >
          Initialize Sandbox
        </button>
        <button
          onClick={onViewDemo}
          className="rounded border border-slate-700 bg-transparent px-8 py-3 text-sm font-medium text-slate-300 transition hover:bg-slate-800 hover:text-white focus:outline-none"
        >
          View Diagnostics
        </button>
      </div>
    </section>
  );
}

export default Hero;
