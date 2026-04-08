from src.app.config import Config
from src.core.chatbot.prompts import build_assistant_prompt
from src.core.tools.weather_tool import WeatherTool
from src.infra.openai.chat_completions_client import ChatCompletionsClient
from src.infra.openai.responses_client import ResponsesClient


class ChatAgent:
    def __init__(self, config: Config):
        self._config = config
        self._weather_tool = WeatherTool()

        if self._config.mode == "responses":
            self._client = ResponsesClient(config)
        elif self._config.mode == "chat_completions":
            self._client = ChatCompletionsClient(config)
        else:
            raise ValueError(f"Unsupported mode: {self._config.mode}")

    def reply(self, user_message: str, poetic: bool = False) -> str:
        system_prompt = build_assistant_prompt(poetic=poetic)

        if self._config.mode == "chat_completions":
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ]
            return self._client.create_completion(
                messages,
                tools=[self._weather_tool.definition],
                tool_handlers={
                    self._weather_tool.name: self._weather_tool.execute,
                },
            )

        if self._config.mode == "responses":
            return self._client.create_response(
                instructions=system_prompt,
                user_input=user_message,
                tools=[self._weather_tool.definition],
                tool_handlers={
                    self._weather_tool.name: self._weather_tool.execute},
            )

        raise ValueError(f"Unsupported mode: {self._config.mode}")
