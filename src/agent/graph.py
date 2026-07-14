"""
Граф агента на LangGraph.
Реализует цикл: вопрос → поиск → ответ.
"""
from typing import Annotated, Literal
from typing_extensions import TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage

from src.agent.tools import ALL_TOOLS
from src.agent.prompts import SYSTEM_PROMPT
from src.utils.config import Config
from src.utils.logger import logger


# Определяем состояние агента
class AgentState(TypedDict):
    """
    Состояние агента — это список сообщений.
    LangGraph автоматически добавляет новые сообщения через add_messages.
    """
    messages: Annotated[list, add_messages]


def create_agent():
    """
    Создаёт скомпилированный граф агента.

    Returns:
        Скомпилированный граф, готовый к запуску.
    """
    # Инициализируем LLM с привязкой инструментов
    llm = ChatOpenAI(
        model=Config.LLM_MODEL,
        temperature=0.2,  # Низкая температура для точных ответов
        api_key=Config.OPENAI_API_KEY,
    )

    # Привязываем инструменты к модели
    llm_with_tools = llm.bind_tools(ALL_TOOLS)

    # Создаём ноду для вызова инструментов
    tool_node = ToolNode(ALL_TOOLS)

    def call_model(state: AgentState) -> dict:
        """
        Вызывает LLM с текущей историей сообщений.

        При первом вызове добавляет системный промпт.
        LLM может вернуть текстовый ответ или запрос на вызов инструментов.
        """
        messages = state["messages"]

        # Добавляем системный промпт если его ещё нет
        if not any(isinstance(m, SystemMessage) for m in messages):
            messages = [SystemMessage(content=SYSTEM_PROMPT)] + list(messages)

        logger.info(f"Вызов LLM ({len(messages)} сообщений в истории)")
        response = llm_with_tools.invoke(messages)

        # Логируем что решила модель
        if hasattr(response, "tool_calls") and response.tool_calls:
            for tc in response.tool_calls:
                logger.info(f"  → вызов инструмента: {tc['name']}")
        else:
            logger.info(f"  → текстовый ответ (первые 100 символов): {str(response.content)[:100]}...")

        return {"messages": [response]}

    def should_continue(state: AgentState) -> Literal["tools", END]:
        """
        Определяет, нужно ли вызывать инструменты или можно завершать.

        Проверяет последнее сообщение: если LLM запросила вызов инструмента —
        идём в tools, иначе завершаем.
        """
        last_message = state["messages"][-1]

        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "tools"

        return END

    # Строим граф
    workflow = StateGraph(AgentState)

    # Добавляем ноды
    workflow.add_node("agent", call_model)
    workflow.add_node("tools", tool_node)

    # Добавляем рёбра
    workflow.add_edge(START, "agent")
    workflow.add_conditional_edges("agent", should_continue)
    workflow.add_edge("tools", "agent")

    # Компилируем
    logger.info("Граф агента скомпилирован")
    return workflow.compile()