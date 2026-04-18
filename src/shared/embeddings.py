from src.shared.clients import embeddings_model
from src.shared.logger import logger

def generate_embedding(text: str) -> list[float]:
    logger.info("Generando embedding...")
    return embeddings_model.embed_query(text)