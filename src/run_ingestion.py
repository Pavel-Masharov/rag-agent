"""
Скрипт для запуска ingestion pipeline.
Загружает документы из data/raw, разбивает на чанки и сохраняет в ChromaDB.
"""
from src.ingestion.pipeline import run_ingestion_pipeline
from src.utils.logger import logger


def main():
    """Точка входа."""
    try:
        run_ingestion_pipeline()
        logger.info("Ingestion pipeline завершён успешно.")
    except Exception as e:
        logger.error(f"Ошибка: {e}")
        raise


if __name__ == "__main__":
    main()