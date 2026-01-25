from typing import List

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker, DeclarativeBase, Mapped, mapped_column

DATABASE_URL = "sqlite:///requests.db"

engine = create_engine(
    url=DATABASE_URL,
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase):
    """Base class for SQLAlchemy models."""
    pass


class ChatRequest(Base):
    """Single stored Gemini request/response pair."""
    __tablename__ = "chat_requests"

    id: Mapped[int] = mapped_column(primary_key=True)
    ip_address: Mapped[str] = mapped_column(index=True)
    prompt: Mapped[str]
    response: Mapped[str]


def get_user_requests(ip_address: str) -> List[ChatRequest]:
    """
    Return all stored requests for a given IP address.
    """
    with SessionLocal() as db:
        query = select(ChatRequest).where(ChatRequest.ip_address == ip_address)
        result = db.execute(query)
        return list(result.scalars().all())


def add_request_data(ip_address: str, prompt: str, response: str) -> None:
    """
    Save prompt/response pair into DB.
    """
    with SessionLocal() as db:
        item = ChatRequest(
            ip_address=ip_address,
            prompt=prompt,
            response=response
        )
        db.add(item)
        db.commit()
