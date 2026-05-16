"""Document Analysis Agent - analyzes documents and extracts key information."""

from .base import BaseAgent


class DocumentAgent(BaseAgent):
    """Agent for document analysis and information extraction."""

    name = "document"
    description = "分析文档，提取关键信息和风险点"

    def run(self, input_data: str, **kwargs) -> str:
        """Analyze a document and extract key information.

        Args:
            input_data: Document text content.
            **kwargs: Optional 'compare_with' for multi-doc comparison.

        Returns:
            Structured analysis as markdown.
        """
        compare_with = kwargs.get("compare_with")
        if compare_with:
            user_message = (
                "请对比分析以下两份文档：\n\n"
                f"=== 文档 A ===\n{input_data}\n\n"
                f"=== 文档 B ===\n{compare_with}"
            )
        else:
            user_message = f"请分析以下文档：\n\n{input_data}"
        return self._call_llm(user_message)
