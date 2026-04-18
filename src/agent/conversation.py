# src/agent/conversation.py
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from src.shared.clients import llm
from src.shared.load_prompts import load_prompt
from src.shared.logger import logger


def build_messages(history: list[dict], user_input: str) -> list:
    system_prompt = load_prompt("system_prompt.txt")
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


def should_summarize(history: list[dict]) -> bool:
    from src.shared.config import MAX_EXCHANGES
    user_messages = [m for m in history if m["role"] == "user"]
    return len(user_messages) >= MAX_EXCHANGES