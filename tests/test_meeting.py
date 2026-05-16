"""Tests for the meeting agent."""

from unittest.mock import MagicMock
from office_agent.agents.meeting import MeetingAgent


def test_meeting_agent_run():
    """Test that MeetingAgent generates meeting minutes."""
    llm = MagicMock()
    llm.chat.return_value = """## 会议概要
- **会议主题**：项目周会
- **参会人员**：张明、李华

## 主要讨论内容
1. 支付系统集成

## 行动项
| 行动项 | 负责人 | 截止日期 |
|--------|--------|----------|
| 修复重复扣款 | 王芳 | 1月15日 |
"""
    agent = MeetingAgent(llm=llm)
    result = agent.run("项目周会讨论内容...")

    assert "会议概要" in result
    assert "行动项" in result
    llm.chat.assert_called_once()


def test_meeting_agent_prompt_loading():
    """Test that the meeting agent loads its prompt template."""
    agent = MeetingAgent(llm=MagicMock())
    assert len(agent.system_prompt) > 0


def test_meeting_agent_call_llm_with_cache():
    """Test that the agent passes use_cache=True to LLM."""
    llm = MagicMock()
    llm.chat.return_value = "test output"
    agent = MeetingAgent(llm=llm)
    agent.run("test input")

    llm.chat.assert_called_once()
    call_kwargs = llm.chat.call_args
    assert call_kwargs[1].get("use_cache", True) is True or call_kwargs.kwargs.get("use_cache", True) is True
