import React from "react";

function Hero({ onStartPractice, onViewDemo }) {
  return (
    <section className="mx-auto w-full max-w-6xl px-6 py-16 text-center md:py-24">
      <h1 className="mx-auto max-w-4xl text-4xl font-bold leading-tight text-slate-900 md:text-6xl">
        AI Interviews to Practice. Real Insights to Improve.
      </h1>
      <p className="mx-auto mt-6 max-w-3xl text-lg text-slate-600">
        Practice technical interviews with real-time voice analysis and structured AI feedback.
      </p>

      <div className="mt-10 flex flex-col items-center justify-center gap-4 sm:flex-row">
        <button
          onClick={onStartPractice}
          className="rounded-xl bg-slate-900 px-6 py-3 text-sm font-semibold text-white shadow-sm transition hover:bg-slate-700"
        >
          Start Practice
        </button>
        <button
          onClick={onViewDemo}
          className="rounded-xl border border-slate-300 bg-white px-6 py-3 text-sm font-semibold text-slate-700 shadow-sm transition hover:bg-slate-50"
        >
          View Demo
        </button>
      </div>
    </section>
  );
}

export default Hero;
