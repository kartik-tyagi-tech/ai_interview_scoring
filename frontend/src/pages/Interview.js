import React, { useEffect, useState, useRef } from "react";
import { startInterview, submitAnswer } from "../api/interviewApi";

function Interview() {
  const [question, setQuestion] = useState("");
  const [history, setHistory] = useState([]);
  const [report, setReport] = useState(null);
  const [questionNumber, setQuestionNumber] = useState(1);
  const [isRecording, setIsRecording] = useState(false);
  const [isLoading, setIsLoading] = useState(false);

  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const streamRef = useRef(null);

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

    setHistory((prev) => [...prev, entry]);
    stopMicrophone();
    setIsLoading(false);

    if (response.data.interview_complete) {
      setReport(response.data.final_report);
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

  if (report) {
    return (
      <div style={container}>
        <div style={card}>
          <h2>Interview Completed 🎉</h2>
          <h3>Overall Score: {report.overall_score}</h3>

          <div style={reportBox}>
            <p><strong>Average Clarity:</strong> {report.average_clarity}</p>
            <p><strong>Average Fluency:</strong> {report.average_fluency}</p>
            <p><strong>Average Relevance:</strong> {report.average_relevance}</p>
            <p><strong>Average Confidence:</strong> {report.average_confidence}</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div style={container}>
      <div style={card}>
        <h2 style={{ marginBottom: 10 }}>AI Interview System</h2>
        <h3 style={{ color: "#555" }}>Question {questionNumber}</h3>

        <p style={questionStyle}>{question}</p>

        {isRecording && (
          <div style={recordingBadge}>
            🎤 Recording...
          </div>
        )}

        {isLoading && (
          <div style={loadingStyle}>
            Evaluating response...
          </div>
        )}

        <div style={{ marginTop: 30 }}>
          {history.map((item, index) => (
            <div key={index} style={answerCard}>
              <h4>Question {index + 1}</h4>
              <p><strong>Your Answer:</strong> {item.transcript}</p>

              <div style={scoreRow}>
                <span>Clarity: {item.clarity?.toFixed(2)}</span>
                <span>Fluency: {item.fluency?.toFixed(2)}</span>
                <span>Relevance: {item.relevance?.toFixed(2)}</span>
                <span>Confidence: {item.confidence?.toFixed(2)}</span>
              </div>

              <h4 style={{ marginTop: 8 }}>
                Final Score: {item.final_score?.toFixed(2)}
              </h4>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

const container = {
  minHeight: "100vh",
  display: "flex",
  justifyContent: "center",
  alignItems: "center",
  background: "linear-gradient(135deg, #eef2f7, #dfe9f3)",
  padding: 20
};

const card = {
  background: "white",
  padding: 40,
  borderRadius: 16,
  width: "100%",
  maxWidth: 800,
  boxShadow: "0 10px 30px rgba(0,0,0,0.08)"
};

const questionStyle = {
  fontSize: 20,
  marginTop: 10,
  marginBottom: 20,
  fontWeight: 500
};

const recordingBadge = {
  background: "#ff4d4f",
  color: "white",
  padding: "8px 16px",
  borderRadius: 20,
  display: "inline-block",
  fontWeight: "bold",
  animation: "pulse 1s infinite"
};

const loadingStyle = {
  marginTop: 10,
  color: "#555",
  fontStyle: "italic"
};

const answerCard = {
  background: "#f8f9fb",
  padding: 20,
  borderRadius: 12,
  marginBottom: 15,
  border: "1px solid #e6e9ef"
};

const scoreRow = {
  display: "flex",
  justifyContent: "space-between",
  marginTop: 10,
  fontSize: 14,
  color: "#555"
};

const reportBox = {
  background: "#f8f9fb",
  padding: 20,
  borderRadius: 12,
  marginTop: 20
};

export default Interview;