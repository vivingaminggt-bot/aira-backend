import time
import uuid
from contextlib import closing
from pathlib import Path
from typing import Literal

import sqlite3
from fastapi import APIRouter
from pydantic import BaseModel, Field

DB_PATH = Path(__file__).resolve().parent.parent / "aira.db"
router = APIRouter()


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with closing(get_conn()) as conn, conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS feedback (
                id TEXT PRIMARY KEY,
                request_id TEXT NOT NULL,
                session_id TEXT,
                rating TEXT NOT NULL,
                question TEXT,
                answer TEXT,
                correction TEXT,
                status TEXT NOT NULL,
                created_at REAL NOT NULL
            )
        """)


class FeedbackIn(BaseModel):
    request_id: str = Field(min_length=1, max_length=64)
    session_id: str | None = Field(default=None, max_length=64)
    rating: Literal["helpful", "wrong", "stale"]
    question: str | None = Field(default=None, max_length=1000)
    answer: str | None = Field(default=None, max_length=2000)
    correction: str | None = Field(default=None, max_length=2000)


class FeedbackOut(BaseModel):
    id: str
    status: str
    message: str


@router.post("/api/feedback", response_model=FeedbackOut)
def submit_feedback(item: FeedbackIn):
    feedback_id = str(uuid.uuid4())
    needs_review = item.rating != "helpful" or bool(item.correction)
    status = "needs_review" if needs_review else "recorded"

    with closing(get_conn()) as conn, conn:
        conn.execute(
            "INSERT INTO feedback VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (feedback_id, item.request_id, item.session_id, item.rating,
             item.question, item.answer, item.correction, status, time.time()),
        )

    if needs_review:
        message = "Thanks. Your feedback was saved for human review and has not changed the knowledge base."
    else:
        message = "Thanks for the feedback."
    return FeedbackOut(id=feedback_id, status=status, message=message)