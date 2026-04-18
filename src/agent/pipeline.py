# src/agent/pipeline.py
from src.agent.book_detector import detect_book, fetch_book_metadata
from src.agent.conversation import chat, should_summarize
from src.agent.summary import close_session
from src.db.database import get_or_create_author, get_or_create_book, save_session_exchange
from src.shared.logger import logger


def run():
    logger.info("Arrancando sesión de lectura...")
    print("\n¡Hola! Contame, ¿qué estás leyendo o qué terminaste de leer?\n")

    history = []
    current_book = None

    while True:
        user_input = input("Vos: ").strip()

        if not user_input:
            continue

        if user_input.lower() in ["salir", "exit", "chau"]:
            logger.info("Sesión terminada por el usuario")
            print("\n¡Hasta la próxima!\n")
            break

        # ── Detectar libro ────────────────────────────────
        if current_book is None:
            detected = detect_book(user_input)

            if detected:
                metadata = fetch_book_metadata(detected["title"], detected["author"])
                author = get_or_create_author(
                    name=detected["author"],
                    bio=metadata.get("bio")
                )
                current_book = get_or_create_book(
                    title=detected["title"],
                    author_id=author.id,
                    year=metadata.get("year"),
                    genre=metadata.get("genre")
                )
                logger.info(f"Libro activo: {current_book.title}")

        # ── Conversar ─────────────────────────────────────
        response = chat(history, user_input)
        print(f"\nAsistente: {response}\n")

        # ── Guardar intercambio ───────────────────────────
        if current_book:
            save_session_exchange(
                book_id=current_book.id,
                question=response,
                answer=user_input
            )

        history.append({"role": "user", "content": user_input})
        history.append({"role": "assistant", "content": response})

        # ── Proponer resumen ──────────────────────────────
        if current_book and should_summarize(history):
            print("\nAsistente: ¿Querés que hagamos un resumen de lo que charlamos?\n")
            confirmacion = input("Vos: ").strip().lower()

            if confirmacion in ["si", "sí", "dale", "yes"]:
                close_session(
                    book_id=current_book.id,
                    book_title=current_book.title,
                    history=history
                )
                print("\nAsistente: ¡Listo! Resumen guardado. ¿Querés hablar de otro libro?\n")
                history = []
                current_book = None