"""
Загрузчики документов из разных форматов.
"""
from pathlib import Path
from typing import List

from langchain_community.document_loaders import TextLoader
from langchain_core.documents import Document

from src.utils.logger import logger


def load_markdown_files(directory: Path) -> List[Document]:
    """
    Загружает все Markdown-файлы из указанной директории.

    Использует TextLoader с указанием кодировки UTF-8.
    Структура заголовков будет извлечена позже через MarkdownHeaderTextSplitter.

    Args:
        directory: Путь к директории с .md файлами.

    Returns:
        Список объектов Document.
    """
    if not directory.exists():
        raise FileNotFoundError(f"Директория {directory} не найдена")

    md_files = list(directory.glob("*.md"))
    if not md_files:
        raise ValueError(f"В директории {directory} нет .md файлов")

    logger.info(f"Найдено {len(md_files)} Markdown-файлов")

    documents: List[Document] = []
    for file_path in md_files:
        try:
            loader = TextLoader(str(file_path), encoding="utf-8")
            docs = loader.load()
            # Добавляем источник в метаданные каждого документа
            for doc in docs:
                doc.metadata["source_file"] = file_path.name
            documents.extend(docs)
            logger.info(f"Загружен: {file_path.name} ({len(doc.page_content)} символов)")
        except Exception as e:
            logger.error(f"Ошибка при загрузке {file_path.name}: {e}")

    logger.info(f"Всего загружено документов: {len(documents)}")
    return documents


def load_text_files(directory: Path) -> List[Document]:
    """
    Загружает все текстовые файлы из директории.

    Args:
        directory: Путь к директории с .txt файлами.

    Returns:
        Список объектов Document.
    """
    if not directory.exists():
        raise FileNotFoundError(f"Директория {directory} не найдена")

    txt_files = list(directory.glob("*.txt"))
    if not txt_files:
        logger.info("Текстовых файлов не найдено")
        return []

    documents: List[Document] = []
    for file_path in txt_files:
        try:
            loader = TextLoader(str(file_path), encoding="utf-8")
            docs = loader.load()
            for doc in docs:
                doc.metadata["source_file"] = file_path.name
            documents.extend(docs)
        except Exception as e:
            logger.error(f"Ошибка при загрузке {file_path.name}: {e}")

    logger.info(f"Загружено {len(documents)} текстовых файлов")
    return documents


def load_all_documents(data_dir: Path) -> List[Document]:
    """
    Загружает все поддерживаемые типы документов из data_dir.

    Args:
        data_dir: Путь к директории с исходными данными.

    Returns:
        Объединённый список всех загруженных документов.
    """
    all_docs: List[Document] = []

    # Загружаем Markdown
    try:
        md_docs = load_markdown_files(data_dir)
        all_docs.extend(md_docs)
    except (FileNotFoundError, ValueError) as e:
        logger.warning(f"Markdown файлы не загружены: {e}")

    # Загружаем текстовые файлы
    try:
        txt_docs = load_text_files(data_dir)
        all_docs.extend(txt_docs)
    except (FileNotFoundError, ValueError) as e:
        logger.warning(f"Текстовые файлы не загружены: {e}")

    if not all_docs:
        raise ValueError(f"Не удалось загрузить ни одного документа из {data_dir}")

    logger.info(f"Итого загружено документов: {len(all_docs)}")
    return all_docs