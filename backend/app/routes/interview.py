from fastapi import APIRouter, UploadFile, File
import os
import sys

# Ensure project root is importable when running this file directly.
if os.path.dirname(os.path.dirname(os.path.abspath(__file__))) not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app.services.interview_session import InterviewSession
from backend.app.services.asr_service import transcribe_audio_bytes
import numpy as np

router = APIRouter()

# Global session (single user for now)
session = InterviewSession()


@router.get("/start")
async def start_interview():
    global session
    session = InterviewSession()

    question = session.get_next_question()

    return {
        "question": question
    }


@router.post("/answer")
async def submit_answer(file: UploadFile = File(...)):
    global session

    audio_bytes = await file.read()
    print("Audio bytes size:", len(audio_bytes))
    transcript, audio_array = transcribe_audio_bytes(audio_bytes)
    print("TRANSCRIPT:", transcript)

    duration = 12

    clarity, fluency, relevance, confidence, final_score = session.evaluate(
        transcript,
        audio_array,
        duration
    )

    next_question = session.get_next_question()

    if next_question is None:
        report = session.generate_report()
        return {
            "transcript": transcript,
            "clarity": clarity,
            "fluency": fluency,
            "relevance": relevance,
            "confidence": confidence,
            "final_score": final_score,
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
        "next_question": next_question,
        "interview_complete": False
    }