# Office Agent Hub

多智能体办公自动化平台，基于 Claude API 构建，通过多个专业 Agent 协作完成复杂办公任务。

## 架构

```
┌─────────────────────────────────────────────┐
│              用户交互层 (CLI)                  │
├─────────────────────────────────────────────┤
│           编排引擎 (Orchestrator)              │
│    负责任务分解、Agent 调度、结果聚合          │
├────────┬────────┬────────┬─────────────────┤
│ 会议   │ 文档   │ 邮件   │ 周报             │
│ Agent  │ Agent  │ Agent  │ Agent            │
├────────┴────────┴────────┴─────────────────┤
│         Claude API (Anthropic SDK)          │
│         + Prompt Caching 优化               │
└─────────────────────────────────────────────┘
```

## 功能模块

- **会议纪要 Agent**：从会议记录中提取要点、决策、行动项，生成结构化纪要
- **文档分析 Agent**：文档摘要、关键信息提取、风险点识别、多文档对比
- **邮件 Agent**：根据场景描述生成专业邮件草稿，支持多种语气风格
- **周报 Agent**：从工作记录生成结构化周报，支持团队汇总
- **编排引擎**：接收自然语言请求，智能分解任务，调度多个 Agent 协作完成

## 安装

```bash
pip install -e .
```

## 使用

```bash
# 交互式 CLI
office-agent

# 直接指定任务
office-agent meeting examples/meeting_notes.txt
office-agent report examples/weekly_work.txt
office-agent email --scenario "回复客户关于项目延期的邮件"
office-agent document examples/sample_doc.txt
```

## 环境变量

```bash
export ANTHROPIC_API_KEY="your-api-key"
```

## 技术栈

- Python 3.11+
- Anthropic Python SDK (Claude API + Prompt Caching)
- Rich (终端美化)
- PyYAML (配置管理)
- pytest (测试)

## 项目结构

```
office-agent-hub/
├── src/office_agent/
│   ├── main.py           # CLI 入口
│   ├── orchestrator.py   # 编排引擎
│   ├── agents/           # 专业 Agent
│   ├── prompts/          # Prompt 模板
│   └── utils/            # 工具模块
├── examples/             # 示例数据
└── tests/                # 测试
```
