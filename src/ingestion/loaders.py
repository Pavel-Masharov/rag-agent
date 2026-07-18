"""
Загрузчики документов из разных форматов.
"""
from pathlib import Path
from typing import List

from langchain_community.document_loaders import TextLoader, PyPDFLoader, Docx2txtLoader
from langchain_core.documents import Document

from src.utils.logger import logger


def load_markdown_files(directory: Path) -> List[Document]:
    """Загружает Markdown-файлы."""
    if not directory.exists():
        raise FileNotFoundError(f"Директория {directory} не найдена")

    md_files = list(directory.glob("*.md"))
    documents: List[Document] = []

    for file_path in md_files:
        try:
            loader = TextLoader(str(file_path), encoding="utf-8")
            docs = loader.load()
            for doc in docs:
                doc.metadata["source_file"] = file_path.name
                doc.metadata["file_type"] = "markdown"
            documents.extend(docs)
            logger.info(f"Загружен: {file_path.name} ({len(doc.page_content)} символов)")
        except Exception as e:
            logger.error(f"Ошибка при загрузке {file_path.name}: {e}")

    logger.info(f"Markdown: загружено {len(documents)} документов")
    return documents


def load_pdf_files(directory: Path) -> List[Document]:
    """Загружает PDF-файлы."""
    if not directory.exists():
        return []

    pdf_files = list(directory.glob("*.pdf"))
    if not pdf_files:
        return []

    logger.info(f"Найдено {len(pdf_files)} PDF-файлов")
    documents: List[Document] = []

    for file_path in pdf_files:
        try:
            loader = PyPDFLoader(str(file_path))
            docs = loader.load()
            for doc in docs:
                doc.metadata["source_file"] = file_path.name
                doc.metadata["file_type"] = "pdf"
            documents.extend(docs)
            logger.info(f"Загружен PDF: {file_path.name} ({len(docs)} страниц)")
        except Exception as e:
            logger.error(f"Ошибка при загрузке PDF {file_path.name}: {e}")

    return documents


def load_docx_files(directory: Path) -> List[Document]:
    """Загружает DOCX-файлы."""
    if not directory.exists():
        return []

    docx_files = list(directory.glob("*.docx"))
    if not docx_files:
        return []

    logger.info(f"Найдено {len(docx_files)} DOCX-файлов")
    documents: List[Document] = []

    for file_path in docx_files:
        try:
            loader = Docx2txtLoader(str(file_path))
            docs = loader.load()
            for doc in docs:
                doc.metadata["source_file"] = file_path.name
                doc.metadata["file_type"] = "docx"
            documents.extend(docs)
            logger.info(f"Загружен DOCX: {file_path.name} ({len(doc.page_content)} символов)")
        except Exception as e:
            logger.error(f"Ошибка при загрузке DOCX {file_path.name}: {e}")

    return documents


def load_text_files(directory: Path) -> List[Document]:
    """Загружает текстовые файлы."""
    if not directory.exists():
        return []

    txt_files = list(directory.glob("*.txt"))
    if not txt_files:
        return []

    documents: List[Document] = []
    for file_path in txt_files:
        try:
            loader = TextLoader(str(file_path), encoding="utf-8")
            docs = loader.load()
            for doc in docs:
                doc.metadata["source_file"] = file_path.name
                doc.metadata["file_type"] = "text"
            documents.extend(docs)
        except Exception as e:
            logger.error(f"Ошибка при загрузке {file_path.name}: {e}")

    return documents


def load_all_documents(data_dir: Path) -> List[Document]:
    """Загружает все поддерживаемые типы документов."""
    all_docs: List[Document] = []

    all_docs.extend(load_markdown_files(data_dir))
    all_docs.extend(load_pdf_files(data_dir))
    all_docs.extend(load_docx_files(data_dir))
    all_docs.extend(load_text_files(data_dir))

    if not all_docs:
        raise ValueError(f"Не удалось загрузить ни одного документа из {data_dir}")

    # Считаем статистику по типам
    file_types = {}
    for doc in all_docs:
        ft = doc.metadata.get("file_type", "unknown")
        file_types[ft] = file_types.get(ft, 0) + 1

    logger.info(f"Итого загружено: {len(all_docs)} документов")
    for ft, count in file_types.items():
        logger.info(f"  {ft}: {count}")

    return all_docs

