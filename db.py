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


def delete_request_by_id(request_id: int, ip_address: str) -> bool:
    """
    Delete a single chat request by id.
    Only deletes if the record belongs to the given IP
    (security: user can delete only own history).

    Returns:
        True if a row was deleted, False if not found or IP mismatch.
    """
    with SessionLocal() as db:
        query = select(ChatRequest).where(
            ChatRequest.id == request_id,
            ChatRequest.ip_address == ip_address,
        )
        row = db.execute(query).scalars().one_or_none()
        if row is None:
            return False
        db.delete(row)
        db.commit()
        return True


def delete_all_requests_for_ip(ip_address: str) -> int:
    """
    Delete all chat requests for the given IP address.

    Returns:
        Number of deleted rows.
    """
    with SessionLocal() as db:
        query = select(ChatRequest).where(ChatRequest.ip_address == ip_address)
        rows = list(db.execute(query).scalars().all())
        for row in rows:
            db.delete(row)
        db.commit()
        return len(rows)
