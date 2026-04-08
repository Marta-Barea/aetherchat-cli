import json
from collections.abc import Callable
from typing import Any, Literal, TypedDict

from openai import OpenAI
from src.app.config import Config


class ChatMessage(TypedDict):
    role: Literal["system", "user", "assistant"]
    content: str


class ChatCompletionsClient:
    def __init__(self, config: Config):
        self._config = config
        self._client = OpenAI(api_key=self._config.api_key)

    def create_completion(
        self,
        messages: list[ChatMessage],
        tools: list[dict] | None = None,
        tool_handlers: dict[str, Callable[[dict], str]] | None = None,
    ) -> str:
        if not tools:
            completion = self._client.chat.completions.create(
                model=self._config.model,
                max_completion_tokens=self._config.max_output_tokens,
                temperature=self._config.temperature,
                messages=messages,
            )
            return self._final_text_or_fallback(completion.choices[0])

        conversation: list[dict[str, Any]] = list(messages)
        chat_tools = self._normalize_tools_for_chat_completions(tools)
        handlers = tool_handlers or {}

        for _ in range(4):
            completion = self._client.chat.completions.create(
                model=self._config.model,
                max_completion_tokens=self._config.max_output_tokens,
                temperature=self._config.temperature,
                messages=conversation,
                tools=chat_tools,
            )

            choice = completion.choices[0]
            message = choice.message
            content = self._extract_message_text(message.content)
            tool_calls = getattr(message, "tool_calls", None) or []

            if not tool_calls:
                return self._final_text_or_fallback(choice)

            conversation.append(
                self._assistant_message_to_dict(message, content))

            for tool_call in tool_calls:
                function = getattr(tool_call, "function", None)
                function_name = getattr(function, "name", "")
                raw_arguments = getattr(function, "arguments", "{}") or "{}"
                tool_call_id = getattr(tool_call, "id", "")

                handler = handlers.get(function_name)
                if handler is None:
                    output = json.dumps(
                        {
                            "ok": False,
                            "error": f"No existe handler para la función '{function_name}'.",
                        },
                        ensure_ascii=False,
                    )
                else:
                    try:
                        parsed_arguments = json.loads(raw_arguments)
                    except json.JSONDecodeError:
                        parsed_arguments = {}

                    try:
                        output = handler(parsed_arguments)
                    except Exception as exc:
                        output = json.dumps(
                            {
                                "ok": False,
                                "error": f"Error ejecutando '{function_name}': {exc}",
                            },
                            ensure_ascii=False,
                        )

                conversation.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call_id,
                        "content": output,
                    }
                )

        return "No he podido completar la llamada a herramientas en el límite de iteraciones."

    def create_completion_stream(self, messages: list[ChatMessage]):
        stream = self._client.chat.completions.create(
            model=self._config.model,
            max_completion_tokens=self._config.max_output_tokens,
            temperature=self._config.temperature,
            messages=messages,
            stream=True,
        )

        for chunk in stream:
            delta = chunk.choices[0].delta.content
            if delta:
                yield delta

    @staticmethod
    def _extract_message_text(content: Any) -> str:
        if isinstance(content, str):
            return content.strip()

        if not isinstance(content, list):
            return ""

        parts: list[str] = []
        for part in content:
            text_value = ""

            if isinstance(part, dict):
                text_value = str(part.get("text") or "")
            else:
                text_value = str(getattr(part, "text", "") or "")

            if text_value:
                parts.append(text_value)

        return "\n".join(parts).strip()

    def _final_text_or_fallback(self, choice: Any) -> str:
        content = self._extract_message_text(choice.message.content)
        if content:
            return content

        finish_reason = getattr(choice, "finish_reason", None)
        if finish_reason == "length":
            return (
                "No pude terminar la respuesta por límite de tokens. "
                "Prueba subiendo OPENAI_MAX_OUTPUT_TOKENS."
            )

        return (
            "No se recibió texto del modelo en chat_completions. "
            "Verifica OPENAI_MODEL y OPENAI_MAX_OUTPUT_TOKENS."
        )

    @staticmethod
    def _assistant_message_to_dict(message: Any, content: str) -> dict[str, Any]:
        tool_calls_raw = getattr(message, "tool_calls", None) or []
        tool_calls: list[dict[str, Any]] = []

        for tool_call in tool_calls_raw:
            function = getattr(tool_call, "function", None)
            function_name = getattr(function, "name", "")
            raw_arguments = getattr(function, "arguments", "{}") or "{}"
            tool_calls.append(
                {
                    "id": getattr(tool_call, "id", ""),
                    "type": "function",
                    "function": {
                        "name": function_name,
                        "arguments": raw_arguments,
                    },
                }
            )

        return {
            "role": "assistant",
            "content": content,
            "tool_calls": tool_calls,
        }

    @staticmethod
    def _normalize_tools_for_chat_completions(tools: list[dict]) -> list[dict[str, Any]]:
        normalized_tools: list[dict[str, Any]] = []

        for tool in tools:
            if "function" in tool:
                normalized_tools.append(tool)
                continue

            normalized_tools.append(
                {
                    "type": "function",
                    "function": {
                        "name": tool.get("name"),
                        "description": tool.get("description", ""),
                        "parameters": tool.get("parameters", {"type": "object", "properties": {}}),
                    },
                }
            )

        return normalized_tools
