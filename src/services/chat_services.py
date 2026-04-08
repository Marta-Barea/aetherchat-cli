from src.core.chatbot.agent import ChatAgent


class ChatService:
    def __init__(self, agent: ChatAgent):
        self._agent = agent

    def chat(self, user_message: str) -> str:
        return self._agent.reply(user_message=user_message, poetic=True)
