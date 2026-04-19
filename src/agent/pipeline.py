from src.agent.book_detector import detect_book, fetch_book_metadata
from src.agent.conversation import chat, should_summarize
from src.agent.summary import close_session
from src.db.database import get_or_create_author, get_or_create_book, save_session_exchange
from src.shared.logger import logger

SUMMARY_TRIGGERS = ["resumen", "resumir", "cerrar", "terminar", "listo", "dale"]
EXIT_TRIGGERS = ["salir", "exit", "chau", "chau!"]


def wants_summary(user_input: str) -> bool:
    return any(palabra in user_input.lower() for palabra in SUMMARY_TRIGGERS)


def run():
    logger.info("Arrancando sesión de lectura...")
    print("\n¡Hola! Contame, ¿qué terminaste de leer?\n")

    history = []
    current_book = None
    waiting_for_summary_confirmation = False

    # ── Loop 1: detectar libro ────────────────────────────
    while current_book is None:
        user_input = input("Vos: ").strip()
        if not user_input:
            continue
        if any(palabra in user_input.lower() for palabra in EXIT_TRIGGERS):
            print("\n¡Hasta la próxima!\n")
            return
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

            # ── Arrancar conversación ─────────────────────
            opening = chat(history, f"Terminé de leer {current_book.title} de {detected['author']}")
            print(f"\nAsistente: {opening}\n")
            history.append({"role": "user", "content": f"Terminé de leer {current_book.title}"})
            history.append({"role": "assistant", "content": opening})

        else:
            print("\nNo entendí qué libro leíste. ¿Me podés decir el título y el autor?\n")

    # ── Loop 2: conversación ──────────────────────────────
    while True:
        user_input = input("Vos: ").strip()
        if not user_input:
            continue

        if any(palabra in user_input.lower() for palabra in EXIT_TRIGGERS):
            logger.info("Sesión terminada por el usuario")
            print("\n¡Hasta la próxima!\n")
            break

        # Confirmar resumen
        if waiting_for_summary_confirmation:
            if any(palabra in user_input.lower() for palabra in ["si", "sí", "dale", "yes", "listo"]):
                close_session(
                    book_id=current_book.id,
                    book_title=current_book.title,
                    history=history
                )
                history = []
                current_book = None
                run()
                return
            else:
                print("\nOk, seguimos.\n")
                waiting_for_summary_confirmation = False
            continue

        # Usuario pide resumen explícitamente
        if wants_summary(user_input):
            waiting_for_summary_confirmation = True
            print("\nAsistente: ¿Querés que hagamos un resumen de lo que charlamos?\n")
            continue

        # Conversar
        response = chat(history, user_input)
        print(f"\nAsistente: {response}\n")

        save_session_exchange(
            book_id=current_book.id,
            question=response,
            answer=user_input
        )

        history.append({"role": "user", "content": user_input})
        history.append({"role": "assistant", "content": response})

        # Proponer resumen automático
        if should_summarize(history):
            waiting_for_summary_confirmation = True
            print("\nAsistente: ¿Querés que hagamos un resumen de lo que charlamos?\n")