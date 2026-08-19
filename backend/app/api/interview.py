from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.concurrency import run_in_threadpool
import uuid
import time
from backend.app.services.interview_session import InterviewSession
from backend.app.services.asr_service import transcribe_audio_bytes
from backend.app.db.database import save_interview_report

router = APIRouter()

# Global session dictionary (Multi-user safe)
active_sessions = {}

@router.get("/start")
async def start_interview(domain: str = "dsa"):
    session_id = str(uuid.uuid4())
    session = InterviewSession(domain)
    
    # Store session safely in memory map
    active_sessions[session_id] = session

    question = session.get_next_question()

    return {
        "session_id": session_id,
        "question": question["text"],
        "difficulty": question["difficulty"]
    }


@router.post("/answer")
async def submit_answer(file: UploadFile = File(...), session_id: str = Form(...)):
    session = active_sessions.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session expired or invalid")

    audio_bytes = await file.read()
    
    # Run Whisper in background thread pool to prevent freezing
    transcript, audio_array, archive_wav = await run_in_threadpool(transcribe_audio_bytes, audio_bytes)

    # Calculate exact word-per-minute audio duration dynamically using 16kHz sample rate
    duration = len(audio_array) / 16000
    # Add a safety net of 1.0 second minimum
    if duration < 1.0: duration = 1.0

    # Run XGBoost in background thread pool to prevent freezing
    clarity, fluency, relevance, confidence, final_score = await run_in_threadpool(
        session.evaluate,
        transcript,
        audio_array,
        duration,
        archive_wav
    )

    # -------------------------
    # Feedback Logic
    # -------------------------
    feedback = []
    strengths = []

    # Weaknesses
    if final_score == 0.0:
        feedback.append("No answer provided in the recording")
    else:
        if clarity < 3:
            feedback.append("Answer lacks clear structure or grammar issues detected")
        if fluency < 3:
            feedback.append("Too many filler words or pauses detected")
        if relevance < 3:
            feedback.append("Answer is not well aligned with the question")
        if confidence < 3:
            feedback.append("Low confidence detected in speech")

    # Strengths
    if clarity >= 4:
        strengths.append("Clear and well-structured answer")
    if fluency >= 4:
        strengths.append("Fluent and smooth delivery")
    if relevance >= 4:
        strengths.append("Strong relevance to the question")
    if confidence >= 4:
        strengths.append("Confident speaking style")

    next_question = session.get_next_question()

    # -------------------------
    # FINAL RESPONSE
    # -------------------------

    if next_question is None:
        report = session.generate_report()
        
        # Save to database
        await run_in_threadpool(save_interview_report, session_id, session.domain, report)
        
        # Clean up memory
        del active_sessions[session_id]

        return {
            "transcript": transcript,
            "clarity": clarity,
            "fluency": fluency,
            "relevance": relevance,
            "confidence": confidence,
            "final_score": final_score,
            "feedback": feedback,
            "strengths": strengths,
            "interview_complete": True,
            "final_report": report
        }

    return {
        "transcript": transcript,
        "clarity": clarity,
        "fluency": fluency,
        "relevance": relevance,
        "confidence": confidence,
        "final_score": final_score,
        "feedback": feedback,
        "strengths": strengths,
        "next_question": next_question["text"],
        "difficulty": next_question["difficulty"],
        "interview_complete": False
    }