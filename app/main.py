import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI
from pydantic import BaseModel, Field

from app.admin import init_admin_tables, router as admin_router
from app.answers import answer_question
from app.documents import init_docs_table, router as documents_router
from app.feedback import init_db, router as feedback_router
from app.knowledge import load_knowledge
from app.memory import SessionStore
from app.recommend import recommend
from app.search import SearchIndex

state = {}

ACTION_ANSWERS = {
    "interests_cleared": "Done. I've removed your course interest from this session. I don't retain it after a reset.",
    "session_cleared": "Done. I've cleared everything from this session. I don't retain any of it.",
}


@asynccontextmanager
async def lifespan(app):
    records = load_knowledge()
    state["index"] = SearchIndex(records)
    state["record_count"] = len(records)
    state["memory"] = SessionStore()
    init_db()
    init_docs_table()
    init_admin_tables()
    yield
    state.clear()


app = FastAPI(title="AIRA Assistant API", version="0.1.0", lifespan=lifespan)
app.include_router(feedback_router)
app.include_router(documents_router)
app.include_router(admin_router)


class ChatRequest(BaseModel):
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()), max_length=64)
    message: str = Field(min_length=1, max_length=1000)


class ChatResponse(BaseModel):
    request_id: str
    session_id: str
    answer: str
    answer_status: str
    citations: list[str]
    confidence: float
    needs_human_confirmation: bool
    matched_title: str | None
    session_preferences: dict


class RecommendRequest(BaseModel):
    goal: str = Field(min_length=2, max_length=300)
    time_available_months: int | None = Field(default=None, ge=1, le=60)
    budget_inr: int | None = Field(default=None, ge=0)


def build_response(session_id, answer, status, citations, confidence, needs, matched):
    return ChatResponse(
        request_id=str(uuid.uuid4()),
        session_id=session_id,
        answer=answer,
        answer_status=status,
        citations=citations,
        confidence=confidence,
        needs_human_confirmation=needs,
        matched_title=matched,
        session_preferences=state["memory"].snapshot(session_id),
    )


@app.get("/api/health")
def health():
    return {"status": "ok", "records_loaded": state.get("record_count", 0)}


@app.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    action = state["memory"].update_from_message(req.session_id, req.message)
    if action:
        return build_response(req.session_id, ACTION_ANSWERS[action],
                              "session_memory", [], 1.0, False, None)

    result = answer_question(req.message, state["index"])
    return build_response(req.session_id, result.answer, result.answer_status,
                          result.citations, result.confidence,
                          result.needs_human_confirmation, result.matched_title)


@app.post("/api/sessions/{session_id}/reset")
def reset_session(session_id: str):
    state["memory"].reset(session_id)
    return {"status": "reset", "session_id": session_id}


@app.post("/api/recommendations")
def recommendations(req: RecommendRequest):
    return recommend(req.goal, state["index"], req.time_available_months, req.budget_inr)
