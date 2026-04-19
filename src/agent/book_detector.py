# src/agent/book_detector.py
import json
from langchain_core.messages import HumanMessage
from src.shared.clients import llm
from src.shared.load_prompts import load_prompt, clean_json
from src.shared.logger import logger


def detect_book(user_input: str) -> dict | None:
    logger.info("Detectando libro en el input...")
    prompt = load_prompt("detect_book.txt").format(user_input=user_input)
    response = llm.invoke([HumanMessage(content=prompt)])

    try:
        result = json.loads(clean_json(response.content))
        if result:
            logger.info(f"Libro detectado: {result['title']} de {result['author']}")
        return result
    except json.JSONDecodeError:
        logger.warning("No se detectó ningún libro")
        return None


def fetch_book_metadata(title: str, author: str) -> dict:
    logger.info(f"Buscando metadatos: {title} de {author}")
    prompt = load_prompt("fetch_metadata.txt").format(title=title, author=author)
    response = llm.invoke([HumanMessage(content=prompt)])

    try:
        return json.loads(clean_json(response.content))
    except json.JSONDecodeError:
        logger.warning("No se pudieron obtener metadatos")
        return {"year": None, "genre": None, "bio": None}
    

