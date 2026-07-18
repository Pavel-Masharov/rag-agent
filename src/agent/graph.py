"""
Граф агента на LangGraph с поддержкой стриминга.
"""
from typing import Annotated, Literal, AsyncIterator, Dict, Any
from typing_extensions import TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage, AIMessageChunk

from src.agent.tools import ALL_TOOLS
from src.agent.prompts import SYSTEM_PROMPT
from src.utils.config import Config
from src.utils.logger import logger


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]


def create_agent():
    """Создаёт скомпилированный граф агента."""
    llm = ChatOpenAI(
        model=Config.LLM_MODEL,
        temperature=0.2,
        api_key=Config.OPENAI_API_KEY,
        streaming=True,  # Включаем стриминг
    )

    llm_with_tools = llm.bind_tools(ALL_TOOLS)
    tool_node = ToolNode(ALL_TOOLS)

    def call_model(state: AgentState) -> dict:
        """Вызывает LLM с текущей историей сообщений."""
        messages = state["messages"]

        if not any(isinstance(m, SystemMessage) for m in messages):
            messages = [SystemMessage(content=SYSTEM_PROMPT)] + list(messages)

        logger.info(f"Вызов LLM ({len(messages)} сообщений)")
        response = llm_with_tools.invoke(messages)

        if hasattr(response, "tool_calls") and response.tool_calls:
            for tc in response.tool_calls:
                logger.info(f"  → инструмент: {tc['name']}")

        return {"messages": [response]}

    def should_continue(state: AgentState) -> Literal["tools", END]:
        """Определяет, нужно ли вызывать инструменты."""
        last_message = state["messages"][-1]
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "tools"
        return END

    workflow = StateGraph(AgentState)
    workflow.add_node("agent", call_model)
    workflow.add_node("tools", tool_node)
    workflow.add_edge(START, "agent")
    workflow.add_conditional_edges("agent", should_continue)
    workflow.add_edge("tools", "agent")

    logger.info("Граф агента скомпилирован (стриминг включён)")
    return workflow.compile()


async def stream_agent_response(messages: list) -> AsyncIterator[str]:
    """
    Генератор для стриминга ответа агента.
    Возвращает токены по мере генерации.
    """
    llm = ChatOpenAI(
        model=Config.LLM_MODEL,
        temperature=0.2,
        api_key=Config.OPENAI_API_KEY,
        streaming=True,
    )

    llm_with_tools = llm.bind_tools(ALL_TOOLS)

    full_messages = [SystemMessage(content=SYSTEM_PROMPT)] + list(messages)

    async for chunk in llm_with_tools.astream(full_messages):
        if hasattr(chunk, "content") and chunk.content:
            yield chunk.content