# src/agent/agent.py
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from src.shared.config import OPENAI_API_KEY, OPENAI_MODEL, OPENAI_TEMPERATURE, OPENAI_MAX_TOKENS, OPENAI_EMBEDDING_MODEL
from src.shared.logger import logger
from pathlib import Path


# ── Clientes ──────────────────────────────────────────────

llm = ChatOpenAI(
    api_key=OPENAI_API_KEY,
    model=OPENAI_MODEL,
    temperature=OPENAI_TEMPERATURE,
    max_tokens=OPENAI_MAX_TOKENS
)

embeddings_model = OpenAIEmbeddings(
    api_key=OPENAI_API_KEY,
    model=OPENAI_EMBEDDING_MODEL
)


# ── Prompts ───────────────────────────────────────────────

def load_prompt(filename: str) -> str:
    path = Path(__file__).parent.parent.parent / "prompts" / filename
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

system_prompt = load_prompt("system_prompt.txt")


# ── Embeddings ────────────────────────────────────────────

def generate_embedding(text: str) -> list[float]:
    logger.info("Generando embedding...")
    return embeddings_model.embed_query(text)


# ── Conversación ──────────────────────────────────────────

def build_messages(history: list[dict], user_input: str) -> list:
    messages = [SystemMessage(content=system_prompt)]

    for msg in history:
        if msg["role"] == "user":
            messages.append(HumanMessage(content=msg["content"]))
        else:
            messages.append(AIMessage(content=msg["content"]))

    messages.append(HumanMessage(content=user_input))
    return messages


def chat(history: list[dict], user_input: str) -> str:
    logger.info("Enviando mensaje al modelo...")
    messages = build_messages(history, user_input)
    response = llm.invoke(messages)
    logger.info("Respuesta recibida")
    return response.content


# ── Metadatos del libro ───────────────────────────────────

def extract_book_metadata(title: str, author: str) -> dict:
    logger.info(f"Extrayendo metadatos: {title} de {author}")

    prompt = f"""Devolvé un JSON con los siguientes campos para el libro "{title}" de {author}:
    - year (int): año de publicación
    - genre (str): género literario en español (Ensayo, Novela, Biografía, etc)
    - bio (str): biografía breve del autor en 2-3 oraciones, en español

    Respondé SOLO con el JSON, sin explicaciones ni markdown."""

    response = llm.invoke([HumanMessage(content=prompt)])

    import json
    try:
        return json.loads(response.content)
    except json.JSONDecodeError:
        logger.warning("No se pudo parsear el JSON de metadatos")
        return {"year": None, "genre": None, "bio": None}


# ── Resumen final ─────────────────────────────────────────

def generate_summary(history: list[dict], book_title: str) -> str:
    logger.info(f"Generando resumen para: {book_title}")

    summary_template = load_prompt("summary_template.txt")
    history_text = "\n".join([f"{m['role'].upper()}: {m['content']}" for m in history])

    prompt = summary_template.format(
        book_title=book_title,
        history=history_text
    )

    response = llm.invoke([HumanMessage(content=prompt)])
    return response.content