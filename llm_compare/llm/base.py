from abc import ABC, abstractmethod


class LLMClient(ABC):
    """Abstract base for all LLM provider clients."""

    @abstractmethod
    def generate(self, prompt: str) -> str:
        """Send a prompt and return the response text."""
