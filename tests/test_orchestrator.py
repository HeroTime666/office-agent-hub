"""Tests for the orchestrator module."""

import json
from unittest.mock import MagicMock, patch
from office_agent.orchestrator import Orchestrator


def make_mock_llm(response_text: str):
    """Create a mock LLM client that returns a fixed response."""
    llm = MagicMock()
    llm.chat.return_value = response_text
    llm.get_usage_stats.return_value = {
        "total_input_tokens": 100,
        "total_output_tokens": 200,
        "total_tokens": 300,
        "cache_hits": 0,
        "cache_misses": 1,
    }
    return llm


def test_analyze_request_single_agent():
    """Test that analyze_request returns a valid plan for a single-agent task."""
    plan_json = json.dumps({
        "tasks": [{"agent": "meeting", "description": "生成会议纪要", "input_hint": "会议记录"}],
        "summary": "处理会议记录"
    })
    llm = make_mock_llm(f"```json\n{plan_json}\n```")
    orch = Orchestrator(llm=llm)

    plan = orch.analyze_request("帮我整理这个会议记录")

    assert "tasks" in plan
    assert len(plan["tasks"]) == 1
    assert plan["tasks"][0]["agent"] == "meeting"


def test_analyze_request_multi_agent():
    """Test that analyze_request can plan multi-agent tasks."""
    plan_json = json.dumps({
        "tasks": [
            {"agent": "meeting", "description": "生成会议纪要", "input_hint": "会议记录"},
            {"agent": "email", "description": "撰写跟进邮件", "input_hint": "会议行动项"},
        ],
        "summary": "处理会议并撰写跟进邮件"
    })
    llm = make_mock_llm(plan_json)
    orch = Orchestrator(llm=llm)

    plan = orch.analyze_request("整理会议记录并给相关人员发邮件")

    assert len(plan["tasks"]) == 2


def test_run_single_meeting():
    """Test running the meeting agent directly."""
    llm = make_mock_llm("## 会议纪要\n- 要点1\n- 要点2")
    orch = Orchestrator(llm=llm)

    result = orch.run_single("meeting", "测试会议内容")

    assert "会议纪要" in result
    llm.chat.assert_called_once()


def test_run_single_unknown_agent():
    """Test that run_single raises ValueError for unknown agents."""
    orch = Orchestrator(llm=MagicMock())
    try:
        orch.run_single("nonexistent", "test")
        assert False, "Should have raised ValueError"
    except ValueError as e:
        assert "未知" in str(e)


def test_execute_plan():
    """Test executing a task plan."""
    llm = make_mock_llm("测试输出")
    orch = Orchestrator(llm=llm)

    plan = {
        "tasks": [
            {"agent": "meeting", "description": "test"},
            {"agent": "report", "description": "test"},
        ]
    }
    results = orch.execute_plan(plan, "test input")

    assert "meeting" in results
    assert "report" in results


def test_get_usage_stats():
    """Test usage stats aggregation."""
    llm = make_mock_llm("test")
    orch = Orchestrator(llm=llm)
    orch.run_single("meeting", "test")

    stats = orch.get_usage_stats()
    assert stats["total_tokens"] == 300
