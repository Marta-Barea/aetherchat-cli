import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


class Config:
    def __init__(self) -> None:
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.model = os.getenv("OPENAI_MODEL", "gpt-5.4-mini")
        self.mode = os.getenv("OPENAI_MODE", "responses")
        self.log_level = os.getenv("LOG_LEVEL", "INFO")

        try:
            self.max_output_tokens = int(
                os.getenv("OPENAI_MAX_OUTPUT_TOKENS", "500"))
        except ValueError as exc:
            raise ValueError(
                "OPENAI_MAX_OUTPUT_TOKENS must be an integer") from exc

        try:
            self.temperature = float(os.getenv("OPENAI_TEMPERATURE", "0.7"))
        except ValueError as exc:
            raise ValueError("OPENAI_TEMPERATURE must be a number") from exc

        if not self.api_key:
            raise ValueError("Missing OPENAI_API_KEY")

        if self.mode not in {"responses", "chat_completions"}:
            raise ValueError(
                "OPENAI_MODE must be 'responses' or 'chat_completions'")


config = Config()
