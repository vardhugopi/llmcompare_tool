import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv


@dataclass
class Settings:
    claude_api_key: str = ""
    openai_api_key: str = ""
    gemini_api_key: str = ""

    claude_model: str = "claude-sonnet-4-20250514"
    openai_model: str = "gpt-4o"
    gemini_model: str = "gemini-2.0-flash"

    @classmethod
    def load(cls, env_path: str | None = None) -> "Settings":
        if env_path:
            load_dotenv(env_path)
        else:
            # Walk up from this file to find .env
            project_root = Path(__file__).resolve().parent.parent
            load_dotenv(project_root / ".env")

        return cls(
            claude_api_key=os.getenv("ANTHROPIC_API_KEY", ""),
            openai_api_key=os.getenv("OPENAI_API_KEY", ""),
            gemini_api_key=os.getenv("GEMINI_API_KEY", ""),
            claude_model=os.getenv("CLAUDE_MODEL", cls.claude_model),
            openai_model=os.getenv("OPENAI_MODEL", cls.openai_model),
            gemini_model=os.getenv("GEMINI_MODEL", cls.gemini_model),
        )

    def validate_key(self, provider: str) -> str | None:
        """Return the key if set, or None with a message."""
        key_map = {
            "claude": self.claude_api_key,
            "gpt": self.openai_api_key,
            "gemini": self.gemini_api_key,
        }
        key = key_map.get(provider, "")
        if not key:
            return None
        return key
