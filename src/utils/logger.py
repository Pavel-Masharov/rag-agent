"""
Настройка логирования.
"""
import logging
import sys


def setup_logger(name: str = "rag_agent", level: int = logging.INFO) -> logging.Logger:
    """Создаёт и настраивает логгер."""
    logger = logging.getLogger(name)

    if logger.handlers:
        return logger

    logger.setLevel(level)

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    return logger


logger = setup_logger()

# """
# Настройка логирования.
# """
# import logging
# import sys
#
#
# def setup_logger(name: str = "rag_agent", level: int = logging.INFO) -> logging.Logger:
#     """
#     Создаёт и настраивает логгер.
#
#     Args:
#         name: Имя логгера.
#         level: Уровень логирования.
#
#     Returns:
#         Настроенный объект Logger.
#     """
#     logger = logging.getLogger(name)
#
#     # Предотвращаем дублирование хендлеров при повторных вызовах
#     if logger.handlers:
#         return logger
#
#     logger.setLevel(level)
#
#     # Формат сообщений
#     formatter = logging.Formatter(
#         "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
#         datefmt="%Y-%m-%d %H:%M:%S",
#     )
#
#     # Хендлер для вывода в консоль
#     console_handler = logging.StreamHandler(sys.stdout)
#     console_handler.setLevel(level)
#     console_handler.setFormatter(formatter)
#
#     logger.addHandler(console_handler)
#
#     return logger
#
#
# # Готовый логгер для использования во всём проекте
# logger = setup_logger()