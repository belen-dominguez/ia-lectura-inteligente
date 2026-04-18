# tests/test_database.py
import pytest
from src.db.database import (
    get_or_create_author,
    get_or_create_book,
    save_session_exchange,
    get_previous_sessions,
    save_quote,
    get_finished_books,
    save_summary
)
from src.shared.logger import logger


# ── Authors ───────────────────────────────────────────────

def test_get_or_create_author():
    logger.info("Test: get_or_create_author")
    author = get_or_create_author(
        name="Test Author",
        bio="Biografía de prueba"
    )
    assert author.id is not None
    assert author.name == "Test Author"
    logger.info(f"OK — author id: {author.id}")


def test_get_or_create_author_duplicate():
    logger.info("Test: autor duplicado")
    author1 = get_or_create_author(name="Autor Duplicado")
    author2 = get_or_create_author(name="Autor Duplicado")
    assert author1.id == author2.id
    logger.info("OK — mismo id, no se creó duplicado")


# ── Books ─────────────────────────────────────────────────

def test_get_or_create_book():
    logger.info("Test: get_or_create_book")
    author = get_or_create_author(name="Test Author")
    book = get_or_create_book(
        title="Libro de prueba",
        author_id=author.id,
        year=2024,
        genre="Ensayo"
    )
    assert book.id is not None
    assert book.title == "Libro de prueba"
    logger.info(f"OK — book id: {book.id}")


# ── Sessions ──────────────────────────────────────────────

def test_save_and_get_sessions():
    logger.info("Test: save y get sessions")
    author = get_or_create_author(name="Test Author")
    book = get_or_create_book(title="Libro de prueba", author_id=author.id)

    save_session_exchange(
        book_id=book.id,
        question="¿Qué te pareció el libro?",
        answer="Me pareció muy interesante"
    )

    sessions = get_previous_sessions(book.id)
    assert len(sessions) > 0
    logger.info(f"OK — {len(sessions)} sesiones encontradas")


# ── Quotes ────────────────────────────────────────────────

def test_save_quote():
    logger.info("Test: save_quote")
    author = get_or_create_author(name="Test Author")
    book = get_or_create_book(title="Libro de prueba", author_id=author.id)

    quote = save_quote(
        book_id=book.id,
        content="Esta es una cita de prueba",
        page=42,
        reflection="Mi reflexión sobre esta cita"
    )
    assert quote.id is not None
    logger.info(f"OK — quote id: {quote.id}")


# ── Finished books ────────────────────────────────────────

def test_get_finished_books():
    logger.info("Test: get_finished_books")
    books = get_finished_books()
    assert isinstance(books, list)
    logger.info(f"OK — {len(books)} libros terminados")