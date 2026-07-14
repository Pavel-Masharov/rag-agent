"""
Поиск релевантных чанков по запросу.
"""
from typing import List, Optional

from langchain_core.documents import Document
from langchain_chroma import Chroma

from src.retrieval.vector_store import get_vector_store
from src.utils.logger import logger
from src.utils.config import Config


class DocumentRetriever:
    """
    Класс для поиска документов в векторной БД.

    Поддерживает базовый поиск и поиск с фильтрацией по метаданным.
    """

    def __init__(self, collection_name: str = "techflow_docs"):
        """
        Инициализирует retriever и загружает векторную БД.

        Args:
            collection_name: Имя коллекции в ChromaDB.
        """
        self.collection_name = collection_name
        self.vector_store: Optional[Chroma] = None
        self._init_vector_store()

    def _init_vector_store(self) -> None:
        """Загружает векторную БД."""
        self.vector_store = get_vector_store(self.collection_name)
        if self.vector_store is None:
            logger.error("Не удалось инициализировать векторную БД")

    def is_ready(self) -> bool:
        """Проверяет, готова ли БД к поиску."""
        return self.vector_store is not None

    def search(
        self,
        query: str,
        k: int = None,
        filter_source: Optional[str] = None,
    ) -> List[Document]:
        """
        Ищет релевантные чанки по запросу.

        Args:
            query: Поисковый запрос.
            k: Количество возвращаемых чанков (по умолчанию из конфига).
            filter_source: Опциональный фильтр по имени файла-источника.

        Returns:
            Список найденных документов, отсортированный по релевантности.
        """
        if not self.is_ready():
            logger.error("Поиск невозможен: векторная БД не загружена")
            return []

        if k is None:
            k = Config.RETRIEVER_K

        # Формируем фильтр, если указан источник
        search_kwargs = {"k": k}
        if filter_source:
            search_kwargs["filter"] = {"source_file": filter_source}

        try:
            retriever = self.vector_store.as_retriever(
                search_kwargs=search_kwargs
            )
            results = retriever.invoke(query)

            logger.info(
                f"Поиск: '{query[:80]}...' → найдено {len(results)} чанков"
            )
            if filter_source:
                logger.info(f"  (фильтр по источнику: {filter_source})")

            return results

        except Exception as e:
            logger.error(f"Ошибка при поиске: {e}")
            return []

    def get_available_sources(self) -> List[str]:
        """
        Возвращает список уникальных источников в БД.

        Returns:
            Список имён файлов-источников.
        """
        if not self.is_ready():
            return []

        try:
            # Получаем все метаданные из коллекции
            collection = self.vector_store._collection
            results = collection.get()

            sources = set()
            if results and "metadatas" in results and results["metadatas"]:
                for metadata in results["metadatas"]:
                    if metadata and "source_file" in metadata:
                        sources.add(metadata["source_file"])

            return sorted(list(sources))
        except Exception as e:
            logger.error(f"Ошибка при получении источников: {e}")
            return []