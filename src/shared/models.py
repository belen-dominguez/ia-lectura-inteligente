from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

@dataclass
class Author:
    name: str
    bio: Optional[str] = None
    id: Optional[str] = None
    created_at: Optional[datetime] = None

@dataclass
class Book:
    title: str
    author_id: str
    year: Optional[int] = None
    genre: Optional[str] = None
    id: Optional[str] = None
    finish_date: Optional[datetime] = None
    analysis_summary: Optional[str] = None
    created_at: Optional[datetime] = None

@dataclass
class Quote:
    content: str
    book_id: str
    page: Optional[int] = None
    reflection: Optional[str] = None
    id: Optional[str] = None
    created_at: Optional[datetime] = None

@dataclass
class AnalysisSession:
    book_id: str
    question: str
    answer: str
    added_context: Optional[str] = None
    id: Optional[str] = None
    created_at: Optional[datetime] = None

@dataclass
class ConversationMessage:
    role: str        # "user" o "assistant"
    content: str
    created_at: datetime = field(default_factory=datetime.now)