"""
Streamlit-интерфейс для агента TechFlow.
"""
import sys
from pathlib import Path


project_root = Path(__file__).resolve().parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import streamlit as st

from src.agent.graph import create_agent
from src.retrieval.retriever import DocumentRetriever

st.set_page_config(
    page_title="TechFlow AI Ассистент",
    page_icon="🤖",
    layout="wide",
)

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
    Задайте любой вопрос по темам из доступных документов.
    Агент найдёт ответ во внутренней документации.
    """)

    st.divider()
    st.caption("GPT-4o mini + ChromaDB + LangGraph")


@st.cache_resource
def load_agent():
    """Загружает и кэширует агента."""
    return create_agent()


# Инициализация сессии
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
                st.session_state.agent_state["messages"].append(("user", prompt))
                result = agent.invoke(st.session_state.agent_state)
                st.session_state.agent_state = result
                response = result["messages"][-1].content
                st.markdown(response)
                st.session_state.messages.append({"role": "assistant", "content": response})
            except Exception as e:
                st.error(f"Ошибка: {e}")

# Кнопка сброса
if st.button("🔄 Новый диалог"):
    st.session_state.messages = []
    st.session_state.agent_state = {"messages": []}
    st.rerun()
