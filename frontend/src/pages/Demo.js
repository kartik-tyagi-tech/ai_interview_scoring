import React, { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import Navbar from "../components/Navbar";
import InterviewCard from "../components/InterviewCard";
import ReportView from "../components/ReportView";

function Demo() {
  const navigate = useNavigate();
  const [stage, setStage] = useState("question"); // question -> evaluating -> done
  const [currentIndex, setCurrentIndex] = useState(0);
  const [visibleHistory, setVisibleHistory] = useState([]);

  const demoHistory = useMemo(
    () => [
      {
        question: "Explain how a linked list works.",
        transcript:
          "A linked list is a sequence of nodes where each node stores data and a reference (pointer) to the next node. Traversal starts from the head and follows pointers until the end.",
        clarity: 4.1,
        fluency: 3.9,
        relevance: 4.3,
        confidence: 3.6,
        final_score: 4.0,
        feedback: ["Improve answer structure (definition -> explanation -> example)"],
        strengths: ["Strong relevance to the topic", "Clear voice delivery"]
      },
      {
        question: "Difference between stack and queue?",
        transcript:
          "A stack follows LIFO, so the last inserted item is removed first. A queue follows FIFO, so the first inserted item is removed first. Typical stack operations are push and pop, while queue operations are enqueue and dequeue.",
        clarity: 4.2,
        fluency: 4.0,
        relevance: 4.4,
        confidence: 3.8,
        final_score: 4.1,
        feedback: [],
        strengths: ["Excellent comparison format", "Good articulation"]
      },
      {
        question: "How does HashMap work internally?",
        transcript:
          "HashMap calculates a hash from the key, maps it to a bucket index, and stores key-value pairs there. On collisions, entries share a bucket and are resolved by linked nodes or tree structures depending on implementation.",
        clarity: 3.9,
        fluency: 3.8,
        relevance: 4.5,
        confidence: 3.7,
        final_score: 4.0,
        feedback: ["Could be slightly more concise in explaining collision resolution"],
        strengths: ["Highly accurate technical details", "Confident delivery"]
      }
    ],
    []
  );

  const demoReport = useMemo(
    () => ({
      overall_score: 4.0,
      average_clarity: 4.1,
      average_fluency: 3.9,
      average_relevance: 4.3,
      average_confidence: 3.6,
      skill_gap: {
        clarity: "Medium Gap – Improve answer structure (definition → explanation → example).",
        fluency: "Strong Performance",
        relevance: "Strong Performance",
        confidence: "Medium Gap – Improve voice projection and speaking confidence."
      }
    }),
    []
  );

  useEffect(() => {
    if (stage === "done") return undefined;

    if (stage === "question") {
      const questionTimer = setTimeout(() => setStage("evaluating"), 1800);
      return () => clearTimeout(questionTimer);
    }

    const evaluatingTimer = setTimeout(() => {
      const currentEntry = demoHistory[currentIndex];
      const updatedHistory = [...visibleHistory, currentEntry];
      setVisibleHistory(updatedHistory);

      if (currentIndex === demoHistory.length - 1) {
        setStage("done");
      } else {
        setCurrentIndex((prev) => prev + 1);
        setStage("question");
      }
    }, 1900);

    return () => clearTimeout(evaluatingTimer);
  }, [currentIndex, demoHistory, stage, visibleHistory]);

  const currentQuestion = demoHistory[currentIndex]?.question;

  return (
    <div className="min-h-screen bg-slate-50">
      <Navbar />
      <main className="mx-auto w-full max-w-6xl px-6 py-8">
        <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm md:p-8">
          <p className="text-xs uppercase tracking-wide text-slate-500">Demo</p>
          <h1 className="mt-3 text-2xl font-semibold text-slate-900 md:text-3xl">
            {stage === "evaluating" ? "Evaluating your response..." : currentQuestion}
          </h1>

          <div className="mt-6 flex flex-wrap items-center gap-3">
            {stage === "question" && (
              <div className="inline-flex items-center gap-2 rounded-full bg-indigo-50 px-4 py-2 text-sm font-semibold text-indigo-700">
                <span className="h-2.5 w-2.5 animate-pulse rounded-full bg-indigo-500" />
                Playing demo question {currentIndex + 1}
              </div>
            )}
            {stage === "evaluating" && (
              <div className="inline-flex items-center gap-2 rounded-full bg-indigo-50 px-4 py-2 text-sm font-semibold text-indigo-700">
                <span className="h-2.5 w-2.5 animate-pulse rounded-full bg-indigo-500" />
                Evaluating...
              </div>
            )}
            {stage === "done" && (
              <div className="inline-flex items-center gap-2 rounded-full bg-emerald-50 px-4 py-2 text-sm font-semibold text-emerald-700">
                <span className="h-2.5 w-2.5 animate-pulse rounded-full bg-emerald-500" />
                Demo complete
              </div>
            )}
          </div>

          <div className="mt-6 space-y-4">
            {visibleHistory.length === 0 ? (
              <div className="rounded-xl border border-dashed border-slate-300 bg-slate-50 p-5 text-sm text-slate-600">
                Demo responses will appear here after each simulated question.
              </div>
            ) : (
              visibleHistory.map((item, index) => (
                <InterviewCard key={index} item={item} index={index} />
              ))
            )}
          </div>

          <div className="mt-6 flex flex-col gap-3 sm:flex-row sm:items-center">
            <button
              onClick={() => navigate("/practice")}
              className="rounded-xl bg-slate-900 px-5 py-3 text-sm font-semibold text-white shadow-sm transition hover:bg-slate-700"
            >
              Try Practice
            </button>
          </div>
        </section>

        {stage === "done" && (
          <section className="mt-8">
            <ReportView report={demoReport} />
          </section>
        )}
      </main>
    </div>
  );
}

export default Demo;

