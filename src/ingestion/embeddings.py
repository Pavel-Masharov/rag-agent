"""
Векторизация документов и работа с ChromaDB.
"""
from typing import List, Optional

from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document

from src.utils.logger import logger
from src.utils.config import Config


def get_embeddings() -> OpenAIEmbeddings:
    """
    Создаёт и возвращает объект для эмбеддингов OpenAI.

    Returns:
        Настроенный объект OpenAIEmbeddings.
    """
    return OpenAIEmbeddings(
        model=Config.EMBEDDING_MODEL,
        api_key=Config.OPENAI_API_KEY,
    )


def create_vector_store(
    documents: List[Document],
    collection_name: str = "techflow_docs",
) -> Chroma:
    """
    Создаёт новую векторную БД из списка документов.

    Внимание: если коллекция уже существует, она будет перезаписана.

    Args:
        documents: Список документов (чанков) для векторизации.
        collection_name: Имя коллекции в ChromaDB.

    Returns:
        Объект Chroma для поиска.
    """
    embeddings = get_embeddings()

    logger.info(f"Создаю векторную БД: {collection_name}")
    logger.info(f"Документов для векторизации: {len(documents)}")

    vector_store = Chroma.from_documents(
        documents=documents,
        embedding=embeddings,
        collection_name=collection_name,
        persist_directory=str(Config.CHROMA_DB_DIR),
    )

    logger.info(f"Векторная БД создана и сохранена в {Config.CHROMA_DB_DIR}")
    return vector_store


def load_vector_store(
    collection_name: str = "techflow_docs",
) -> Optional[Chroma]:
    """
    Загружает существующую векторную БД из диска.

    Args:
        collection_name: Имя коллекции.

    Returns:
        Объект Chroma или None, если БД не найдена.
    """
    chroma_dir = Config.CHROMA_DB_DIR

    if not chroma_dir.exists() or not any(chroma_dir.iterdir()):
        logger.warning(f"Векторная БД не найдена в {chroma_dir}")
        return None

    embeddings = get_embeddings()

    try:
        vector_store = Chroma(
            collection_name=collection_name,
            embedding_function=embeddings,
            persist_directory=str(chroma_dir),
        )
        logger.info(f"Векторная БД загружена из {chroma_dir}")
        return vector_store
    except Exception as e:
        logger.error(f"Ошибка загрузки векторной БД: {e}")
        return None