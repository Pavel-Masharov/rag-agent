"""
MCP-инструменты для агента (файловая система).
"""
import json
from pathlib import Path
from typing import List

from langchain_core.tools import tool
from src.utils.logger import logger


@tool
def list_files(directory: str = ".") -> str:
    """
    Показывает список файлов в указанной директории.
    Используй когда нужно узнать какие файлы есть в папке.

    Args:
        directory: Путь к директории (по умолчанию текущая)
    """
    try:
        path = Path(directory).resolve()
        if not path.exists():
            return f"Директория {directory} не найдена"
        if not path.is_dir():
            return f"{directory} не является директорией"

        files = []
        for item in sorted(path.iterdir()):
            prefix = "📁" if item.is_dir() else "📄"
            size = item.stat().st_size if item.is_file() else 0
            if size > 1024 * 1024:
                size_str = f"{size / (1024*1024):.1f} MB"
            elif size > 1024:
                size_str = f"{size / 1024:.0f} KB"
            else:
                size_str = f"{size} B"
            files.append(f"{prefix} {item.name} ({size_str})")

        return f"Содержимое {path}:\n" + "\n".join(files[:50])  # Лимит 50 файлов
    except Exception as e:
        return f"Ошибка при чтении директории: {e}"


@tool
def read_file(filepath: str, max_lines: int = 100) -> str:
    """
    Читает содержимое текстового файла.

    Args:
        filepath: Путь к файлу
        max_lines: Максимальное количество строк для чтения
    """
    try:
        path = Path(filepath).resolve()
        if not path.exists():
            return f"Файл {filepath} не найден"
        if path.stat().st_size > 1024 * 1024:  # Больше 1 MB
            return f"Файл слишком большой ({path.stat().st_size / (1024*1024):.1f} MB)"

        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()[:max_lines]
            content = "".join(lines)
            return f"Содержимое {path.name}:\n```\n{content}\n```"
    except Exception as e:
        return f"Ошибка при чтении файла: {e}"


@tool
def search_files(directory: str, pattern: str) -> str:
    """
    Ищет файлы по имени в директории и поддиректориях.

    Args:
        directory: Директория для поиска
        pattern: Часть имени файла для поиска
    """
    try:
        path = Path(directory).resolve()
        if not path.exists():
            return f"Директория {directory} не найдена"

        matches = []
        for item in path.rglob(f"*{pattern}*"):
            if item.is_file():
                matches.append(str(item.relative_to(path)))

        if not matches:
            return f"Файлы с паттерном '{pattern}' не найдены в {directory}"
        return f"Найдено файлов: {len(matches)}\n" + "\n".join(matches[:20])
    except Exception as e:
        return f"Ошибка при поиске: {e}"


MCP_TOOLS = [list_files, read_file, search_files]