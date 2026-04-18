# src/db/database.py
from supabase import create_client, Client
from src.shared.config import SUPABASE_URL, SUPABASE_KEY, TABLES
from src.shared.logger import logger
from src.shared.models import Author, Book, Quote, AnalysisSession

def get_client() -> Client:
    return create_client(SUPABASE_URL, SUPABASE_KEY)

supabase: Client = get_client()


# ── Authors ──────────────────────────────────────────────

def get_or_create_author(name: str, bio: str = None) -> Author:
    logger.info(f"Buscando autor: {name}")

    result = supabase.table(TABLES["table_authors"])\
        .select("*")\
        .ilike("name", name)\
        .execute()

    if result.data:
        logger.info(f"Autor encontrado: {name}")
        data = result.data[0]
        return Author(id=data["id"], name=data["name"], bio=data["bio"])

    logger.info(f"Creando autor nuevo: {name}")
    result = supabase.table(TABLES["table_authors"])\
        .insert({"name": name, "bio": bio})\
        .execute()

    data = result.data[0]
    return Author(id=data["id"], name=data["name"], bio=data["bio"])


# ── Books ─────────────────────────────────────────────────

def get_or_create_book(title: str, author_id: str, year: int = None, genre: str = None) -> Book:
    logger.info(f"Buscando libro: {title}")

    result = supabase.table(TABLES["table_books"])\
        .select("*")\
        .ilike("title", title)\
        .execute()

    if result.data:
        logger.info(f"Libro encontrado: {title}")
        data = result.data[0]
        return Book(
            id=data["id"],
            title=data["title"],
            author_id=data["author_id"],
            year=data["year"],
            genre=data["genre"],
            analysis_summary=data.get("analysis_summary")
        )

    logger.info(f"Creando libro nuevo: {title}")
    result = supabase.table(TABLES["table_books"])\
        .insert({"title": title, "author_id": author_id, "year": year, "genre": genre})\
        .execute()

    data = result.data[0]
    return Book(id=data["id"], title=data["title"], author_id=data["author_id"])


# ── Sessions ──────────────────────────────────────────────

def save_session_exchange(book_id: str, question: str, answer: str, added_context: str = None) -> AnalysisSession:
    logger.info(f"Guardando intercambio para libro: {book_id}")

    result = supabase.table(TABLES["table_sessions"])\
        .insert({
            "book_id": book_id,
            "question": question,
            "answer": answer,
            "added_context": added_context
        })\
        .execute()

    data = result.data[0]
    return AnalysisSession(
        id=data["id"],
        book_id=data["book_id"],
        question=data["question"],
        answer=data["answer"] 
    )



def get_finished_books() -> list[Book]:
    logger.info("Buscando libros leídos...")

    result = supabase.table(TABLES["table_books"])\
        .select("*")\
        .not_.is_("finish_date", "null")\
        .execute()

    return [
        Book(
            id=b["id"],
            title=b["title"],
            author_id=b["author_id"],
            year=b.get("year"),
            genre=b.get("genre"),
            finish_date=b.get("finish_date"),
            analysis_summary=b.get("analysis_summary")
        )
        for b in result.data
    ]


def save_summary(book_id: str, summary: str, embedding: list[float]) -> None:
    logger.info(f"Guardando resumen para libro: {book_id}")

    supabase.table(TABLES["table_books"])\
        .update({
            "analysis_summary": summary,
            "summary_embedding": embedding
        })\
        .eq("id", book_id)\
        .execute()

    logger.info("Resumen guardado")


def get_previous_sessions(book_id: str) -> list[AnalysisSession]:
    logger.info(f"Buscando sesiones anteriores para libro: {book_id}")

    result = supabase.table(TABLES["table_sessions"])\
        .select("*")\
        .eq("book_id", book_id)\
        .order("created_at")\
        .execute()

    return [
        AnalysisSession(
            id=s["id"],
            book_id=s["book_id"],
            question=s["question"],
            answer=s["answer"],
            added_context=s.get("added_context")
        )
        for s in result.data
    ]


def save_quote(book_id: str, content: str, page: int = None, reflection: str = None) -> Quote:
    logger.info(f"Guardando cita del libro: {book_id}")

    result = supabase.table(TABLES["table_quotes"])\
        .insert({
            "book_id": book_id,
            "content": content,
            "page": page,
            "reflection": reflection
        })\
        .execute()

    data = result.data[0]
    return Quote(id=data["id"], book_id=data["book_id"], content=data["content"])