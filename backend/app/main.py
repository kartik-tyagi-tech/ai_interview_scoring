from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api import interview

app = FastAPI(title="AI Interview API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3009",
        "http://127.0.0.1:3009",
        "http://10.5.0.2:3009"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(interview.router, prefix="/api/interview", tags=["Interview"])