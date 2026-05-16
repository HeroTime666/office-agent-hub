"""Tests for the report agent."""

from unittest.mock import MagicMock
from office_agent.agents.report import ReportAgent


def test_report_agent_run():
    """Test that ReportAgent generates a weekly report."""
    llm = MagicMock()
    llm.chat.return_value = """## 本周工作总结
完成了支付系统上线。

## 已完成事项
| 序号 | 工作内容 | 成果 |
|------|----------|------|
| 1 | 修复并发 bug | 系统稳定 |

## 下周计划
| 序号 | 计划事项 | 优先级 |
|------|----------|--------|
| 1 | 订单模块开发 | 高 |
"""
    agent = ReportAgent(llm=llm)
    result = agent.run("周一：修复了 bug...")

    assert "工作总结" in result
    assert "已完成" in result
    assert "下周计划" in result
    llm.chat.assert_called_once()


def test_report_agent_prompt_template():
    """Test that the report prompt contains expected sections."""
    agent = ReportAgent(llm=MagicMock())
    prompt = agent.system_prompt
    assert "周报" in prompt
    assert "已完成" in prompt or "完成" in prompt
