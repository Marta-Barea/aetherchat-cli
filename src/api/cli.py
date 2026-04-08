from src.services.chat_services import ChatService


def run_cli(chat_service: ChatService) -> None:
    while True:
        user_message = input("Tú: ").strip()

        if user_message.lower() in {"salir", "exit", "quit"}:
            print("Bot: Hasta pronto.")
            break

        if not user_message:
            continue

        response = chat_service.chat(user_message)
        print(f"Bot: {response}")
