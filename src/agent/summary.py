import json
from langchain_core.messages import HumanMessage
from src.shared.clients import llm
from src.shared.load_prompts import load_prompt
from src.shared.logger import logger
from src.shared.embeddings import generate_embedding
from src.db.database import save_summary, get_finished_books


def build_history_text(history: list[dict]) -> str:
    return "\n".join([f"{m['role'].upper()}: {m['content']}" for m in history])


def generate_summary(history: list[dict], book_title: str) -> str:
    logger.info(f"Generando resumen para: {book_title}")

    finished_books = get_finished_books()
    libros_leidos = ", ".join([b.title for b in finished_books])

    prompt = load_prompt("summary_template.txt").format(
        book_title=book_title,
        history=build_history_text(history),
        libros_leidos=libros_leidos
    )

    response = llm.invoke([HumanMessage(content=prompt)])
    return response.content


def close_session(book_id: str, book_title: str, history: list[dict]) -> None:
    logger.info("Generando resumen...")

    summary = generate_summary(history, book_title)

    print(f"\n--- RESUMEN ---\n")
    print(summary)
    print(f"\n---------------\n")

    confirmacion = input("¿Guardamos este resumen? (si/editar/no): ").strip().lower()

    if confirmacion in ["no"]:
        logger.info("Resumen descartado por el usuario")
        print("\nResumen descartado.\n")
        return

    if confirmacion == "editar":
        print("\nEscribí tu resumen corregido (enter dos veces para terminar):\n")
        lines = []
        while True:
            line = input()
            if line == "":
                break
            lines.append(line)
        summary = "\n".join(lines)

    embedding = generate_embedding(summary)
    save_summary(book_id=book_id, summary=summary, embedding=embedding)
    logger.info("Resumen guardado exitosamente")
    print("\nResumen guardado.")
    print("\n¿Querés hablar de otro libro?\n")