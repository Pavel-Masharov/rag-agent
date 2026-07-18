"""
Streamlit-интерфейс с потоковой генерацией ответа.
"""
import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import streamlit as st

from src.agent.graph import create_agent
from src.retrieval.retriever import DocumentRetriever
from src.utils.logger import logger

st.set_page_config(page_title="TechFlow AI Ассистент", page_icon="🤖", layout="wide")
st.title("🤖 TechFlow AI Ассистент")
st.caption("Задайте вопрос по внутренней документации компании")

# Боковая панель
with st.sidebar:
    st.header("📚 Документация")
    retriever = DocumentRetriever()
    if retriever.is_ready():
        sources = retriever.get_available_sources()
        st.subheader("Доступные документы:")
        for src in sources:
            st.markdown(f"• **{src}**")

    st.divider()
    st.header("💡 Примеры вопросов")
    st.markdown("""
    - Какой процесс деплоя?
    - Какие статусы заказа?
    - Что делать при P0 инциденте?
    - Правила для Python кода?
    - Какая политика безопасности?
    """)

    st.divider()
    st.caption("GPT-4o mini + ChromaDB + LangGraph")


@st.cache_resource
def load_agent():
    return create_agent()


if "messages" not in st.session_state:
    st.session_state.messages = []
if "agent_state" not in st.session_state:
    st.session_state.agent_state = {"messages": []}

agent = load_agent()

# История сообщений
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Поле ввода
if prompt := st.chat_input("Задайте вопрос..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Поиск в документации..."):
            try:
                # Добавляем сообщение в состояние агента
                st.session_state.agent_state["messages"].append(("user", prompt))
                # Запускаем агента
                result = agent.invoke(st.session_state.agent_state)
                # Обновляем состояние
                st.session_state.agent_state = result
                # Получаем ответ
                response = result["messages"][-1].content
                # Показываем
                st.markdown(response)
                # Сохраняем
                st.session_state.messages.append({"role": "assistant", "content": response})
            except Exception as e:
                st.error(f"Ошибка: {e}")

# Кнопка сброса
if st.button("🔄 Новый диалог"):
    st.session_state.messages = []
    st.session_state.agent_state = {"messages": []}
    st.rerun()