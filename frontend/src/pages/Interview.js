import React, { useEffect, useState, useRef } from "react";
import { useNavigate } from "react-router-dom";
import { startInterview, submitAnswer } from "../api/interviewApi";
import Navbar from "../components/Navbar";
import InterviewCard from "../components/InterviewCard";

function Interview() {
  const navigate = useNavigate();
  const [question, setQuestion] = useState("");
  const [history, setHistory] = useState([]);
  const [questionNumber, setQuestionNumber] = useState(1);
  const [isRecording, setIsRecording] = useState(false);
  const [isLoading, setIsLoading] = useState(false);

  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const streamRef = useRef(null);

  // Run once on mount for interview bootstrap.
  // eslint-disable-next-line react-hooks/exhaustive-deps
  useEffect(() => {
    startInterviewFlow();
    return cleanup;
  }, []);

  const cleanup = () => {
    stopMicrophone();
    window.speechSynthesis.cancel();
  };

  const startInterviewFlow = async () => {
    const res = await startInterview();
    if (!res.data.question) return;

    setQuestion(res.data.question);
    speakQuestion(res.data.question);
  };

  const speakQuestion = (text) => {
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = "en-US";
    utterance.rate = 1;

    utterance.onend = () => {
      startRecording();
    };

    window.speechSynthesis.speak(utterance);
  };

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      streamRef.current = stream;

      const mediaRecorder = new MediaRecorder(stream);
      mediaRecorderRef.current = mediaRecorder;
      audioChunksRef.current = [];

      mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      };

      mediaRecorder.onstop = handleRecordingStop;

      mediaRecorder.start();
      setIsRecording(true);

      setTimeout(() => {
        if (mediaRecorder.state !== "inactive") {
          mediaRecorder.stop();
        }
      }, 12000);

    } catch (err) {
      console.error("Mic error:", err);
    }
  };

  const handleRecordingStop = async () => {
    setIsRecording(false);
    setIsLoading(true);

    const audioBlob = new Blob(audioChunksRef.current, {
      type: "audio/webm"
    });

    const formData = new FormData();
    formData.append("file", audioBlob);

    const response = await submitAnswer(formData);

    const entry = {
      question,
      transcript: response.data.transcript || "No speech detected",
      clarity: response.data.clarity,
      fluency: response.data.fluency,
      relevance: response.data.relevance,
      confidence: response.data.confidence,
      final_score: response.data.final_score
    };

    const updatedHistory = [...history, entry];
    setHistory(updatedHistory);
    stopMicrophone();
    setIsLoading(false);

    if (response.data.interview_complete) {
      navigate("/report", {
        state: {
          report: response.data.final_report,
          history: updatedHistory
        }
      });
      return;
    }

    setQuestion(response.data.next_question);
    setQuestionNumber((prev) => prev + 1);

    setTimeout(() => {
      speakQuestion(response.data.next_question);
    }, 2000);
  };

  const stopMicrophone = () => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((track) => track.stop());
      streamRef.current = null;
    }
  };

  return (
    <div className="min-h-screen bg-slate-50">
      <Navbar />
      <main className="mx-auto flex w-full max-w-6xl flex-col gap-6 px-6 py-8">
        <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm md:p-8">
          <p className="text-xs uppercase tracking-wide text-slate-500">Question {questionNumber}</p>
          <h1 className="mt-3 text-2xl font-semibold leading-relaxed text-slate-900 md:text-3xl">
            {question || "Loading first question..."}
          </h1>

          <div className="mt-6 flex flex-wrap items-center gap-3">
            {isRecording && (
              <div className="inline-flex items-center gap-2 rounded-full bg-red-50 px-4 py-2 text-sm font-semibold text-red-600">
                <span className="h-2.5 w-2.5 animate-pulse rounded-full bg-red-500" />
                Recording...
              </div>
            )}
            {!isRecording && isLoading && (
              <div className="inline-flex items-center gap-2 rounded-full bg-indigo-50 px-4 py-2 text-sm font-semibold text-indigo-700">
                <span className="h-2.5 w-2.5 animate-pulse rounded-full bg-indigo-500" />
                Evaluating...
              </div>
            )}
            </div>
        </section>

        <section className="space-y-4">
          <h2 className="text-lg font-semibold text-slate-900">Interview History</h2>
          {history.length === 0 && (
            <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-8 text-center text-slate-500">
              Your responses and scores will appear here after each answer.
            </div>
          )}
          {history.map((item, index) => (
            <InterviewCard key={index} item={item} index={index} />
          ))}
        </section>
      </main>
    </div>
  );
}

export default Interview;