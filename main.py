from contextlib import asynccontextmanager
from pathlib import Path
from typing import List
from fastapi import FastAPI, Body, Request, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.responses import FileResponse

from db import Base, engine, get_user_requests, add_request_data
from db import delete_user_requests
from gemini_client import get_answer_from_gemini

""" Pydantic models"""


class PromptIn(BaseModel):
    """Incoming request body schema."""
    prompt: str = Field(..., min_length=1, max_length=4000)


class AnswerOut(BaseModel):
    """Outgoing answer schema."""
    answer: str


class ChatRequestOut(BaseModel):
    """Outgoing stored item schema."""
    id: int
    ip_address: str
    prompt: str
    response: str


class DeleteResultOut(BaseModel):
    """
    Response schema for delete operations.
    Keeping it explicit makes API easier to understand and document.
    """
    deleted: int


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create a tables."""
    Base.metadata.create_all(engine)
    print("All tables are ready!")
    yield


app = FastAPI(
    title="My Startup",
    lifespan=lifespan)

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/", include_in_schema=False)
def ui_index():
    """Serve the main UI page."""
    index_path = STATIC_DIR / "index.html"
    if not index_path.exists():
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="index.html is missing. Create static/index.html",
        )
    return FileResponse(index_path)


@app.get("/health")
def healthcheck():
    return {"status": "ok"}


@app.get("/requests", response_model=List[ChatRequestOut])
def get_my_requests(request: Request):
    """
    Return request history for the current IP.
    """
    ip = request.client.host if request.client else "unknown"
    items = get_user_requests(ip_address=ip)
    # Convert SQLAlchemy objects -> dict-like output
    return [
        ChatRequestOut(
            id=item.id,
            ip_address=item.ip_address,
            prompt=item.prompt,
            response=item.response,
        )
        for item in items
    ]


@app.post("/requests", response_model=AnswerOut)
def send_prompt(request: Request, payload: PromptIn = Body()):
    """Send prompt to Gemini, store result, and return answer."""
    ip = request.client.host if request.client else "unknown"
    try:
        answer = get_answer_from_gemini(payload.prompt)
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc)
        )
    add_request_data(ip_address=ip, prompt=payload.prompt, response=answer)
    return AnswerOut(answer=answer)


@app.delete("/requests", response_model=DeleteResultOut)
def clear_my_history(request: Request):
    """
    Delete *all* stored history for the current IP.

    This keeps the UX simple: one button = wipe history.
    """
    ip = request.client.host if request.client else "unknown"
    deleted = delete_user_requests(ip_address=ip)
    return DeleteResultOut(deleted=deleted)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500",
        "http://localhost:5501",
        "http://127.0.0.1:5501",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)