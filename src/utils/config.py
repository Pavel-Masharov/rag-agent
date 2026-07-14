"""
Центральная конфигурация приложения.
Загружает переменные из .env и предоставляет их через атрибуты класса.
"""
import os
from pathlib import Path
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent.parent

env_path = BASE_DIR / ".env"
if env_path.exists():
    load_dotenv(env_path)
    print(f"[Config] Загружен .env из: {env_path}")
else:
    print(f"[Config] ВНИМАНИЕ: {env_path} не найден!")
    print("[Config] Создайте файл .env с API-ключами в корне проекта.")


class Config:
    """Конфигурация приложения."""

    # API ключи
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    LANGCHAIN_API_KEY: str = os.getenv("LANGCHAIN_API_KEY", "")
    LANGCHAIN_TRACING_V2: str = os.getenv("LANGCHAIN_TRACING_V2", "false")
    LANGCHAIN_PROJECT: str = os.getenv("LANGCHAIN_PROJECT", "rag-agent")

    # Пути к данным
    BASE_DIR: Path = BASE_DIR
    DATA_DIR: Path = BASE_DIR / "data"
    RAW_DATA_DIR: Path = DATA_DIR / "raw"
    CHROMA_DB_DIR: Path = DATA_DIR / "chroma_db"

    # Параметры моделей
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    LLM_MODEL: str = "gpt-4o-mini"

    # Параметры чанкинга
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200

    # Параметры поиска
    RETRIEVER_K: int = 5

    @classmethod
    def validate(cls) -> None:
        """Проверяет наличие обязательных переменных."""
        if not cls.OPENAI_API_KEY:
            raise ValueError(
                "OPENAI_API_KEY не найден. "
                "Добавь его в файл .env в корне проекта."
            )


# Проверка при импорте
try:
    Config.validate()
    print(f"[Config] Корень проекта: {Config.BASE_DIR}")
except ValueError as e:
    print(f"Ошибка конфигурации: {e}")
    raise