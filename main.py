from contextlib import asynccontextmanager
from pathlib import Path
from typing import List
from fastapi import FastAPI, Body, Request, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.responses import FileResponse

from db import (
    Base,
    engine,
    get_user_requests,
    add_request_data,
    delete_request_by_id,
    delete_all_requests_for_ip,
)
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

@app.delete("/requests/{request_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_one_request(request: Request, request_id: int):
    """
    Delete a single chat history entry by id.
    Only the owner (same IP) can delete the record. Returns 404 if not found
    or not owned by the current client.
    """
    ip = request.client.host if request.client else "unknown"
    deleted = delete_request_by_id(request_id=request_id, ip_address=ip)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Request not found or you cannot delete it.",
        )


@app.delete("/requests", status_code=status.HTTP_200_OK)
def delete_all_my_requests(request: Request):
    """
    Delete all chat history for the current client IP.
    Returns the number of deleted entries in the response body.
    """
    ip = request.client.host if request.client else "unknown"
    count = delete_all_requests_for_ip(ip_address=ip)
    return {"deleted": count}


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
