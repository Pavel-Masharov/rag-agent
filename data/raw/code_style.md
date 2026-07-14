# Стандарты кода TechFlow

## Python

### Общие правила
- Следуем PEP 8
- Форматирование через `black` с настройками по умолчанию
- Сортировка импортов через `isort`
- Максимальная длина строки: 100 символов
- Все публичные функции обязаны иметь type hints
- Докстринги в формате Google style

### Именование
- Классы: PascalCase (OrderService, PaymentProcessor)
- Функции и переменные: snake_case (get_order_by_id, user_email)
- Константы: UPPER_SNAKE_CASE (MAX_RETRY_COUNT, DEFAULT_TIMEOUT)
- Приватные методы: с подчёркиванием (_validate_input)

### Пример кода
```python
from typing import Optional, List
from datetime import datetime

def get_orders_by_date(
    start_date: datetime,
    end_date: datetime,
    status: Optional[str] = None
) -> List[Order]:
    """
    Получает список заказов за указанный период.

    Args:
        start_date: Начальная дата периода.
        end_date: Конечная дата периода.
        status: Опциональный фильтр по статусу заказа.

    Returns:
        Список объектов Order, соответствующих критериям.
    """
    ...
```

C# и .NET
Следуем Microsoft C# Coding Conventions

Используем .NET 8

Все публичные методы должны иметь XML-комментарии

Асинхронные методы заканчиваются на Async


Общие правила для всех языков
Коммиты в формате Conventional Commits:
feat: добавлен новый эндпоинт, fix: исправлена ошибка авторизации

Pull Request должен содержать описание и ссылку на задачу

Code review обязательно перед мёржем в develop и main