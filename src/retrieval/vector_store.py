"""
Инициализация и управление векторной БД Chroma.
"""
from typing import Optional

from langchain_chroma import Chroma

from src.ingestion.embeddings import get_embeddings
from src.utils.logger import logger
from src.utils.config import Config


def get_vector_store(collection_name: str = "techflow_docs") -> Optional[Chroma]:
    """
    Загружает существующую векторную БД из диска.

    Args:
        collection_name: Имя коллекции в ChromaDB.

    Returns:
        Объект Chroma для поиска или None, если БД не найдена.
    """
    chroma_dir = Config.CHROMA_DB_DIR

    if not chroma_dir.exists() or not any(chroma_dir.iterdir()):
        logger.error(f"Векторная БД не найдена в {chroma_dir}")
        logger.error("Сначала запустите ingestion pipeline: python -m src.run_ingestion")
        return None

    embeddings = get_embeddings()

    try:
        vector_store = Chroma(
            collection_name=collection_name,
            embedding_function=embeddings,
            persist_directory=str(chroma_dir),
        )
        logger.info(f"Векторная БД загружена, коллекция: {collection_name}")
        return vector_store
    except Exception as e:
        logger.error(f"Ошибка загрузки векторной БД: {e}")
        return None