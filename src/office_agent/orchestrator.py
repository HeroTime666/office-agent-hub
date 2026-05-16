"""Orchestrator - coordinates multiple agents for complex office tasks."""

from typing import Optional
from .utils.llm import LLMClient
from .agents.meeting import MeetingAgent
from .agents.document import DocumentAgent
from .agents.email import EmailAgent
from .agents.report import ReportAgent


AGENT_MAP = {
    "meeting": MeetingAgent,
    "document": DocumentAgent,
    "email": EmailAgent,
    "report": ReportAgent,
}


TASK_ANALYSIS_PROMPT = """你是一个任务分析引擎。用户会给你一个自然语言请求，你需要判断应该调用哪些 Agent 来完成任务。

可用的 Agent：
- meeting: 处理会议记录，生成会议纪要。输入是会议记录文本。
- document: 分析文档，提取关键信息。输入是文档文本。
- email: 撰写邮件草稿。输入是场景描述。
- report: 生成周报。输入是工作记录。

请以 JSON 格式返回任务计划：
```json
{
  "tasks": [
    {
      "agent": "agent_name",
      "description": "该子任务的描述",
      "input_hint": "需要从用户输入中提取什么信息作为该 Agent 的输入"
    }
  ],
  "summary": "整体任务描述"
}
```

注意：
1. 一个请求可能需要多个 Agent 协作
2. 如果用户请求不明确，选择最相关的 Agent
3. 只返回 JSON，不要其他内容"""


class Orchestrator:
    """Coordinates multiple agents to complete complex office tasks."""

    def __init__(self, llm: Optional[LLMClient] = None):
        self.llm = llm or LLMClient()
        self.agents = {name: cls(self.llm) for name, cls in AGENT_MAP.items()}

    def analyze_request(self, user_request: str) -> dict:
        """Use LLM to analyze user request and determine which agents to call.

        Args:
            user_request: Natural language request from user.

        Returns:
            Task plan dict with tasks list.
        """
        import json

        response = self.llm.chat(
            system_prompt=TASK_ANALYSIS_PROMPT,
            user_message=user_request,
            temperature=0.1,
        )

        # Extract JSON from response
        json_start = response.find("{")
        json_end = response.rfind("}") + 1
        if json_start >= 0 and json_end > json_start:
            return json.loads(response[json_start:json_end])
        return {"tasks": [], "summary": "无法解析任务"}

    def execute_plan(self, plan: dict, input_data: str) -> dict:
        """Execute a task plan by dispatching to appropriate agents.

        Args:
            plan: Task plan from analyze_request.
            input_data: Original input data.

        Returns:
            Dict mapping agent names to their outputs.
        """
        results = {}
        for task in plan.get("tasks", []):
            agent_name = task["agent"]
            if agent_name not in self.agents:
                results[agent_name] = f"错误：未知的 Agent '{agent_name}'"
                continue

            agent = self.agents[agent_name]
            try:
                output = agent.run(input_data)
                results[agent_name] = output
            except Exception as e:
                results[agent_name] = f"执行错误：{e}"

        return results

    def run(self, user_request: str, input_data: str) -> dict:
        """Full pipeline: analyze request → execute agents → collect results.

        Args:
            user_request: Natural language description of what to do.
            input_data: Input content (file content, text, etc.).

        Returns:
            Dict with 'plan' and 'results' keys.
        """
        plan = self.analyze_request(user_request)
        results = self.execute_plan(plan, input_data)
        return {"plan": plan, "results": results}

    def run_single(self, agent_name: str, input_data: str, **kwargs) -> str:
        """Run a single agent directly, bypassing the analyzer.

        Args:
            agent_name: Name of the agent to run.
            input_data: Input content.
            **kwargs: Additional args passed to agent.

        Returns:
            Agent output string.
        """
        if agent_name not in self.agents:
            raise ValueError(f"未知的 Agent: {agent_name}。可用: {list(self.agents.keys())}")
        return self.agents[agent_name].run(input_data, **kwargs)

    def get_usage_stats(self) -> dict:
        """Return aggregated LLM usage statistics."""
        return self.llm.get_usage_stats()
