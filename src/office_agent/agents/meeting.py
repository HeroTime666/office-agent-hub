"""Meeting Minutes Agent - extracts structured meeting notes from raw transcripts."""

from .base import BaseAgent


class MeetingAgent(BaseAgent):
    """Agent for generating structured meeting minutes."""

    name = "meeting"
    description = "从会议记录中提取要点、决策和行动项"

    def run(self, input_data: str, **kwargs) -> str:
        """Generate meeting minutes from raw meeting notes/transcript.

        Args:
            input_data: Raw meeting notes or transcript text.

        Returns:
            Structured meeting minutes as markdown.
        """
        user_message = f"请分析以下会议记录并生成结构化会议纪要：\n\n{input_data}"
        return self._call_llm(user_message)
