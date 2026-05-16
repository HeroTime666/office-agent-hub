"""Email Agent - drafts professional emails based on scenario descriptions."""

from .base import BaseAgent


class EmailAgent(BaseAgent):
    """Agent for generating professional email drafts."""

    name = "email"
    description = "根据场景描述生成专业邮件草稿"

    def run(self, input_data: str, **kwargs) -> str:
        """Generate an email draft based on scenario description.

        Args:
            input_data: Scenario description and key information.
            **kwargs: Optional 'tone' for email style override.

        Returns:
            Email draft as markdown.
        """
        tone = kwargs.get("tone", "")
        tone_hint = f"\n请使用{tone}的语气风格。" if tone else ""
        user_message = f"请根据以下场景撰写邮件：\n\n{input_data}{tone_hint}"
        return self._call_llm(user_message)
