"""
Пайплайн загрузки и индексации документов.
Оркестрирует все шаги: загрузка → чанкинг → векторизация.
"""
from pathlib import Path

from src.ingestion.loaders import load_all_documents
from src.ingestion.splitters import split_by_markdown_headers
from src.ingestion.embeddings import create_vector_store
from src.utils.logger import logger
from src.utils.config import Config


def run_ingestion_pipeline(
    data_dir: Path = None,
    collection_name: str = "techflow_docs",
) -> None:
    """
    Запускает полный пайплайн загрузки и индексации документов.

    Шаги:
    1. Загрузка всех документов из data_dir
    2. Разбиение на чанки
    3. Векторизация и сохранение в ChromaDB

    Args:
        data_dir: Директория с исходными документами.
                  По умолчанию Config.RAW_DATA_DIR.
        collection_name: Имя коллекции в ChromaDB.
    """
    if data_dir is None:
        data_dir = Config.RAW_DATA_DIR

    logger.info("=" * 50)
    logger.info("Запуск ingestion pipeline")
    logger.info(f"Директория с данными: {data_dir}")
    logger.info("=" * 50)

    # Шаг 1: Загрузка документов
    logger.info("Шаг 1/3: Загрузка документов...")
    documents = load_all_documents(data_dir)
    logger.info(f"Загружено {len(documents)} документов")

    # Шаг 2: Разбиение на чанки
    logger.info("Шаг 2/3: Разбиение на чанки...")
    chunks = split_by_markdown_headers(documents)

    # Шаг 3: Векторизация
    logger.info("Шаг 3/3: Векторизация и сохранение в ChromaDB...")
    create_vector_store(chunks, collection_name)

    logger.info("=" * 50)
    logger.info("Ingestion pipeline завершён успешно!")
    logger.info(f"Чанков в БД: {len(chunks)}")
    logger.info("=" * 50)