"""
Стратегии разбиения документов на чанки.
"""
from typing import List

from langchain_text_splitters import (
    MarkdownHeaderTextSplitter,
    RecursiveCharacterTextSplitter,
)
from langchain_core.documents import Document

from src.utils.logger import logger
from src.utils.config import Config


def split_by_markdown_headers(documents: List[Document]) -> List[Document]:
    """
    Разбивает Markdown-документы по заголовкам.

    Сначала разделяет по H1, H2, H3, затем внутри каждой секции
    применяет рекурсивное разбиение по размеру.

    Args:
        documents: Список документов для разбиения.

    Returns:
        Список чанков с сохранением иерархии заголовков в метаданных.
    """
    headers_to_split_on = [
        ("#", "header_1"),
        ("##", "header_2"),
        ("###", "header_3"),
    ]

    markdown_splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=headers_to_split_on
    )

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=Config.CHUNK_SIZE,
        chunk_overlap=Config.CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    all_chunks: List[Document] = []

    for doc in documents:
        # Шаг 1: разбиваем по заголовкам
        header_splits = markdown_splitter.split_text(doc.page_content)

        # Шаг 2: внутри каждой секции разбиваем по размеру
        for split in header_splits:
            # Сохраняем метаданные из исходного документа
            split.metadata.update(doc.metadata)
            # Разбиваем на части по размеру
            sub_chunks = text_splitter.split_documents([split])
            all_chunks.extend(sub_chunks)

    if all_chunks:
        avg_size = sum(len(c.page_content) for c in all_chunks) / len(all_chunks)
        logger.info(
            f"Разбито на чанки: {len(documents)} документов → {len(all_chunks)} чанков"
        )
        logger.info(f"Средний размер чанка: {avg_size:.0f} символов")
    else:
        logger.warning("Не создано ни одного чанка!")

    return all_chunks


def split_simple(documents: List[Document]) -> List[Document]:
    """
    Простое рекурсивное разбиение без учёта структуры.
    Используется для plain-text файлов.

    Args:
        documents: Список документов для разбиения.

    Returns:
        Список чанков.
    """
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=Config.CHUNK_SIZE,
        chunk_overlap=Config.CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks = text_splitter.split_documents(documents)
    logger.info(f"Простое разбиение: {len(documents)} → {len(chunks)} чанков")
    return chunks