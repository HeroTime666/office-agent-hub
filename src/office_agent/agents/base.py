"""Base Agent class for all office agents."""

from abc import ABC, abstractmethod
from typing import Optional
from ..utils.llm import LLMClient
from ..utils.file_io import read_prompt


class BaseAgent(ABC):
    """Base class for office automation agents."""

    name: str = "base"
    description: str = "Base agent"

    def __init__(self, llm: Optional[LLMClient] = None):
        self.llm = llm or LLMClient()

    @property
    def system_prompt(self) -> str:
        """Load system prompt from prompts directory."""
        return read_prompt(self.name)

    @abstractmethod
    def run(self, input_data: str, **kwargs) -> str:
        """Execute the agent's main task.

        Args:
            input_data: Primary input (file content, user request, etc.)
            **kwargs: Additional agent-specific parameters.

        Returns:
            Structured output as markdown string.
        """
        pass

    def _call_llm(self, user_message: str, **kwargs) -> str:
        """Call the LLM with the agent's system prompt."""
        return self.llm.chat(
            system_prompt=self.system_prompt,
            user_message=user_message,
            **kwargs,
        )
