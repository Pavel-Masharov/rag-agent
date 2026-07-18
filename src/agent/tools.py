"""
Инструменты агента — функции, которые агент может вызывать.
"""
from typing import List, Optional
from langchain_core.tools import tool

from src.retrieval.retriever import DocumentRetriever
from src.agent.mcp_tools import MCP_TOOLS
from src.utils.logger import logger

# Создаём retriever один раз при импорте модуля
_retriever = DocumentRetriever()


@tool
def search_documentation(query: str) -> str:
    """
    Ищет информацию по запросу во внутренней документации компании TechFlow.
    Используй этот инструмент когда нужно найти информацию о:
    - Архитектуре системы и микросервисах
    - Процессах деплоя и CI/CD
    - Стандартах кода (Python, C#)
    - Проектировании API
    - Онбординге новых сотрудников
    - Реагировании на инциденты

    Args:
        query: Поисковый запрос. Формулируй на русском или английском.
               Примеры: "процесс деплоя", "статусы заказа", "формат ошибок API"

    Returns:
        Текст найденных чанков с указанием источников.
    """
    if not _retriever.is_ready():
        return "Ошибка: база документов не загружена."

    results = _retriever.search(query, k=4)

    if not results:
        return f"По запросу '{query}' ничего не найдено. Попробуй переформулировать."

    formatted = []
    for i, doc in enumerate(results, 1):
        source = doc.metadata.get("source_file", "неизвестно")
        formatted.append(f"[Источник: {source}]\n{doc.page_content}\n")

    return "\n".join(formatted)


@tool
def list_documentation_sources() -> str:
    """
    Возвращает список всех доступных документов (источников) и их краткое содержание.
    Используй когда нужно узнать какие темы доступны в документации,
    или когда пользователь спрашивает "какая документация есть?".
    Также ОБЯЗАТЕЛЬНО вызывай этот инструмент перед тем как сказать что
    "информация не найдена" или "тема не поддерживается".
    """
    if not _retriever.is_ready():
        return "Ошибка: база документов не загружена."

    sources = _retriever.get_available_sources()

    if not sources:
        return "Документы не найдены."

    # Динамически собираем информацию: для каждого файла ищем его первый чанк
    # чтобы понять о чём документ (вместо захардкоженных описаний)
    result = "Доступные документы и их содержание:\n"
    for src in sources:
        # Ищем первый попавшийся чанк из этого документа чтобы понять его тему
        sample = _retriever.search(
            query="основная тема содержание",
            k=1,
            filter_source=src
        )
        if sample:
            preview = sample[0].page_content[:150].replace("\n", " ").replace("#", "").strip()
            result += f"- **{src}**: {preview}...\n"
        else:
            result += f"- **{src}**\n"

    return result


@tool
def search_in_specific_document(query: str, source_file: str) -> str:
    """
    Ищет информацию в конкретном документе.

    Используй когда знаешь какой именно документ нужен
    (например, после вызова list_documentation_sources).

    Args:
        query: Поисковый запрос.
        source_file: Имя файла-источника (например, "deployment.md")

    Returns:
        Текст найденных чанков.
    """
    if not _retriever.is_ready():
        return "Ошибка: база документов не загружена."

    results = _retriever.search(query, k=4, filter_source=source_file)

    if not results:
        return f"В документе {source_file} по запросу '{query}' ничего не найдено."

    formatted = []
    for i, doc in enumerate(results, 1):
        formatted.append(f"[{source_file}]\n{doc.page_content}\n")

    return "\n".join(formatted)


# Список всех инструментов для передачи агенту
ALL_TOOLS = [
    search_documentation,
    list_documentation_sources,
    search_in_specific_document,
] + MCP_TOOLS