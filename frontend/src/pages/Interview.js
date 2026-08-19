import React, { useEffect, useState, useRef } from "react";
import { useNavigate, useLocation } from "react-router-dom";
import { startInterview, submitAnswer } from "../api/interviewApi";
import Navbar from "../components/Navbar";
import InterviewCard from "../components/InterviewCard";

const LOADING_MESSAGES = [
  "Analyzing your answer...",
  "Evaluating clarity...",
  "Generating feedback...",
];

function Interview() {
  const navigate = useNavigate();
  const location = useLocation();
  const domain = location.state?.domain || "dsa";
  const [sessionId, setSessionId] = useState("");
  const [question, setQuestion] = useState("");
  const [history, setHistory] = useState([]);
  const [questionNumber, setQuestionNumber] = useState(1);
  const [timeLeft, setTimeLeft] = useState(0);
  const limitMap = { easy: 45, medium: 60, hard: 90 };
  const [isRecording, setIsRecording] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [loadingMessageIndex, setLoadingMessageIndex] = useState(0);

  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const streamRef = useRef(null);
  const handleRecordingStopRef = useRef();

  // Always keep a fresh reference to the latest handleRecordingStop
  // so the mediaRecorder.onstop event doesn't use a stale closure.
  useEffect(() => {
    handleRecordingStopRef.current = handleRecordingStop;
  });

  // Run once on mount for interview bootstrap.
  useEffect(() => {
    startInterviewFlow();
    return cleanup;
  }, []); // eslint-disable-line react-hooks/exhaustive-deps -- mount-only bootstrap

  useEffect(() => {
    if (!isLoading) {
      setLoadingMessageIndex(0);
      return undefined;
    }
    const id = setInterval(() => {
      setLoadingMessageIndex((prev) => (prev + 1) % LOADING_MESSAGES.length);
    }, 2500);
    return () => clearInterval(id);
  }, [isLoading]);

  // LIVE TIMER HOOK
  useEffect(() => {
    let interval = null;
    if (isRecording && timeLeft > 0) {
      interval = setInterval(() => {
        setTimeLeft((prev) => prev - 1);
      }, 1000);
    } else if (isRecording && timeLeft === 0) {
      triggerStopRecording();
    }
    return () => {
      if (interval) clearInterval(interval);
    };
  }, [isRecording, timeLeft]);

  // Safe wrapper to cleanly shut down MediaRecorder, which then fires its onstop event
  const triggerStopRecording = () => {
    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== "inactive") {
      mediaRecorderRef.current.stop();
    }
  };


  const cleanup = () => {
    stopMicrophone();
    window.speechSynthesis.cancel();
  };

  const startInterviewFlow = async () => {
    try {
      const res = await startInterview(domain);
      if (!res.data.question) return;

      setSessionId(res.data.session_id);
      setTimeLeft(limitMap[res.data.difficulty?.toLowerCase()] || 60);
      setQuestion(res.data.question);
      speakQuestion(res.data.question);
    } catch (err) {
      console.error("Failed to start interview:", err);
      setQuestion("Error: Could not connect to backend. Please ensure server is running.");
    }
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

      mediaRecorder.onstop = () => {
        if (handleRecordingStopRef.current) {
          handleRecordingStopRef.current();
        }
      };

      mediaRecorder.start();
      setIsRecording(true);
    } catch (err) {
      console.error("Mic error:", err);
    }
  };

  const handleRecordingStop = async () => {
    setIsRecording(false);
    setIsLoading(true);
    setLoadingMessageIndex(0);

    const audioBlob = new Blob(audioChunksRef.current, {
      type: "audio/webm",
    });

    const formData = new FormData();
    formData.append("file", audioBlob);
    
    // IMPORTANT: Attach the sessionId so the backend knows which user this is
    formData.append("session_id", sessionId);

    try {
      const response = await submitAnswer(formData);

      const entry = {
        question,
        transcript: response.data.transcript || "No speech detected",
        clarity: response.data.clarity,
        fluency: response.data.fluency,
        relevance: response.data.relevance,
        confidence: response.data.confidence,
        final_score: response.data.final_score,
        feedback: Array.isArray(response.data.feedback) ? response.data.feedback : [],
        strengths: Array.isArray(response.data.strengths) ? response.data.strengths : [],
      };

      const updatedHistory = [...history, entry];
      setHistory(updatedHistory);
      stopMicrophone();
      setIsLoading(false);

      if (response.data.interview_complete) {
        navigate("/report", {
          state: {
            report: response.data.final_report,
            history: updatedHistory,
          },
        });
        return;
      }

      setTimeLeft(limitMap[response.data.difficulty?.toLowerCase()] || 60);
      setQuestion(response.data.next_question);
      setQuestionNumber((prev) => prev + 1);

      setTimeout(() => {
        speakQuestion(response.data.next_question);
      }, 2000);
    } catch (err) {
      console.error("Error evaluating answer:", err);
      setIsLoading(false);
      setQuestion("Error: Failed to evaluate response. Connection issue.");
      stopMicrophone();
    }
  };

  const stopMicrophone = () => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((track) => track.stop());
      streamRef.current = null;
    }
  };

  return (
    <div className="min-h-screen bg-[#030712] text-slate-300 font-mono">
      <Navbar />
      <main className="mx-auto flex w-full max-w-6xl flex-col gap-8 px-4 py-8 sm:px-6">
        <section
          key={questionNumber}
          className="animate-fade-in-up overflow-hidden rounded border border-white/10 bg-[#0a0f1c] shadow-2xl"
        >
          <div className="border-b border-indigo-500/20 bg-indigo-950/20 px-6 py-6 md:px-8 md:py-7">
            <div className="flex flex-wrap items-center gap-3">
              <span className="inline-flex items-center px-3 py-1 text-[10px] font-bold uppercase tracking-widest text-indigo-400 border border-indigo-500/30 bg-indigo-500/10">
                [ STAGE {questionNumber} ]
              </span>
              <span className="text-[10px] tracking-widest text-slate-500 uppercase">// ACOUSTIC SEQUENCE</span>
            </div>
            <h1 className="mt-4 text-xl font-medium tracking-tight text-white md:text-2xl lg:text-[1.65rem]">
              {question || "Sys >> Awaiting prompt parameters..."}
            </h1>
          </div>

          <div className="flex flex-wrap items-center gap-4 px-6 py-5 md:px-8">
            {isRecording && (
              <>
                <div className="flex items-center gap-3 border border-red-500/30 bg-red-500/10 px-4 py-2 text-xs font-medium tracking-widest text-red-500 uppercase shadow-sm">
                  <span>[ REC ]</span>
                  <span className="flex h-4 items-end gap-0.5 pl-1" aria-hidden="true">
                    {[0, 1, 2, 3, 4].map((i) => (
                      <span
                        key={i}
                        className="recording-wave-bar w-[3px] bg-red-500"
                        style={{ height: `${8 + (i % 3) * 4}px`, animationDelay: `${i * 0.12}s` }}
                      />
                    ))}
                  </span>
                </div>
                
                <div className={`flex items-center gap-2 border border-white/10 px-4 py-2 text-xs font-medium tracking-widest tabular-nums shadow-sm transition-colors ${timeLeft <= 10 ? "bg-amber-500/10 text-amber-500 border-amber-500/30 animate-pulse" : "bg-black/30 text-slate-400"}`}>
                  [ T-MINUS ] 00:{timeLeft.toString().padStart(2, '0')}
                </div>
                
                <button
                  onClick={triggerStopRecording}
                  className="bg-indigo-600 px-5 py-2 text-xs font-bold uppercase tracking-widest text-white transition hover:bg-indigo-500 active:scale-95"
                >
                  EXECUTE SEQUENCE
                </button>
              </>
            )}
            {!isRecording && isLoading && (
              <div className="flex max-w-md flex-col gap-1 rounded-full border border-indigo-100 bg-indigo-50 px-5 py-2.5 text-sm font-medium text-indigo-800 shadow-sm">
                <div className="flex items-center gap-2">
                  <span className="relative flex h-2.5 w-2.5">
                    <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-indigo-400 opacity-75" />
                    <span className="relative inline-flex h-2.5 w-2.5 rounded-full bg-indigo-600" />
                  </span>
                  <span className="transition-all duration-300">
                    {LOADING_MESSAGES[loadingMessageIndex]}
                  </span>
                </div>
              </div>
            )}
          </div>
        </section>

        <section className="space-y-4">
          <div className="flex items-center justify-between gap-4">
            <h2 className="text-[10px] font-bold uppercase tracking-widest text-indigo-500">{">>"} INTERVIEW LOGS</h2>
            {history.length > 0 && (
              <span className="text-[10px] uppercase tracking-widest text-slate-600">
                [ {history.length} PARSED ]
              </span>
            )}
          </div>
          {history.length === 0 && (
            <div className="border border-white/5 bg-white/5 p-10 text-center text-slate-600 shadow-inner">
              <p className="text-xs uppercase tracking-widest leading-relaxed">
                / / LOGS NULL. STANDBY FOR ACOUSTIC INPUT.
              </p>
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
