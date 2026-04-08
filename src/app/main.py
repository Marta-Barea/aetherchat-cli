from src.app.config import config
from src.api.cli import run_cli
from src.core.chatbot.agent import ChatAgent
from src.services.chat_services import ChatService


def main() -> None:
    agent = ChatAgent(config)
    chat_service = ChatService(agent)

    run_cli(chat_service)


if __name__ == "__main__":
    main()
