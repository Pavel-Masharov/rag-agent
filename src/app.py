"""
Консольный интерфейс агента TechFlow.
"""
from src.agent.graph import create_agent
from src.utils.logger import logger


def run_console():
    """Запускает агента в интерактивном консольном режиме."""
    print("=" * 60)
    print("Агент TechFlow — поиск по внутренней документации")
    print("Введите 'exit' или 'выход' для завершения")
    print("=" * 60)

    agent = create_agent()
    state = {"messages": []}

    while True:
        try:
            user_input = input("\nВы: ").strip()
            if user_input.lower() in ("exit", "выход", "quit"):
                print("Завершение работы.")
                break
            if not user_input:
                continue

            state["messages"].append(("user", user_input))
            result = agent.invoke(state)
            state = result

            print(f"\nАгент: {result['messages'][-1].content}")

        except KeyboardInterrupt:
            print("\nПрервано.")
            break
        except Exception as e:
            logger.error(f"Ошибка: {e}")


if __name__ == "__main__":
    run_console()