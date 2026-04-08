import json
from collections.abc import Callable

from openai import OpenAI
from src.app.config import Config


class ResponsesClient:
    def __init__(self, config: Config):
        self._config = config
        self._client = OpenAI(api_key=self._config.api_key)

    def create_response(
        self,
        instructions: str,
        user_input: str,
        tools: list[dict] | None = None,
        tool_handlers: dict[str, Callable[[dict], str]] | None = None,
    ) -> str:
        if not tools:
            return "".join(self.create_response_stream(instructions, user_input))

        return self._create_response_with_tools(
            instructions=instructions,
            user_input=user_input,
            tools=tools,
            tool_handlers=tool_handlers or {},
        )

    def create_response_stream(self, instructions: str, user_input: str):
        stream = self._client.responses.create(
            model=self._config.model,
            max_output_tokens=self._config.max_output_tokens,
            temperature=self._config.temperature,
            instructions=instructions,
            input=user_input,
            stream=True,
        )

        for event in stream:
            if event.type == "response.output_text.delta":
                yield event.delta

    def _create_response_with_tools(
        self,
        instructions: str,
        user_input: str,
        tools: list[dict],
        tool_handlers: dict[str, Callable[[dict], str]],
    ) -> str:
        response = self._client.responses.create(
            model=self._config.model,
            max_output_tokens=self._config.max_output_tokens,
            temperature=self._config.temperature,
            instructions=instructions,
            input=user_input,
            tools=tools,
        )

        for _ in range(4):
            function_calls = [
                item for item in response.output if item.type == "function_call"]
            if not function_calls:
                return response.output_text or ""

            tool_outputs = []
            for call in function_calls:
                handler = tool_handlers.get(call.name)
                if handler is None:
                    output = json.dumps(
                        {
                            "ok": False,
                            "error": f"No existe handler para la función '{call.name}'.",
                        },
                        ensure_ascii=False,
                    )
                else:
                    try:
                        parsed_arguments = json.loads(call.arguments or "{}")
                        output = handler(parsed_arguments)
                    except Exception as exc:
                        output = json.dumps(
                            {
                                "ok": False,
                                "error": f"Error ejecutando '{call.name}': {exc}",
                            },
                            ensure_ascii=False,
                        )

                tool_outputs.append(
                    {
                        "type": "function_call_output",
                        "call_id": call.call_id,
                        "output": output,
                    }
                )

            response = self._client.responses.create(
                model=self._config.model,
                max_output_tokens=self._config.max_output_tokens,
                temperature=self._config.temperature,
                instructions=instructions,
                previous_response_id=response.id,
                input=tool_outputs,
                tools=tools,
            )

        return "No he podido completar la llamada a herramientas en el límite de iteraciones."
