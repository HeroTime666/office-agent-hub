"""Weekly Report Agent - generates structured weekly reports from work logs."""

from .base import BaseAgent


class ReportAgent(BaseAgent):
    """Agent for generating structured weekly reports."""

    name = "report"
    description = "从工作记录生成结构化周报"

    def run(self, input_data: str, **kwargs) -> str:
        """Generate a weekly report from work logs.

        Args:
            input_data: Work logs/records for the week.

        Returns:
            Structured weekly report as markdown.
        """
        user_message = f"请根据以下工作记录生成本周周报：\n\n{input_data}"
        return self._call_llm(user_message)
