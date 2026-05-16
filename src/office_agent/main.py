"""CLI entry point for Office Agent Hub."""

import sys
import io

# Fix Windows terminal encoding for Chinese + special characters
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.prompt import Prompt, Confirm
from rich.table import Table
from rich import box

from .orchestrator import Orchestrator
from .utils.file_io import read_file, save_output

console = Console()


def show_banner():
    """Display the application banner."""
    banner = """
[bold cyan]Office Agent Hub[/bold cyan]
[dim]多智能体办公自动化平台[/dim]

[green]可用 Agent：[/green]
  [cyan]meeting[/cyan]   — 会议纪要生成
  [cyan]document[/cyan]  — 文档分析
  [cyan]email[/cyan]     — 邮件撰写
  [cyan]report[/cyan]    — 周报生成
"""
    console.print(Panel(banner, border_style="cyan", box=box.ROUNDED))


def show_usage_stats(orchestrator: Orchestrator):
    """Display token usage statistics."""
    stats = orchestrator.get_usage_stats()
    table = Table(title="Token 使用统计", box=box.SIMPLE)
    table.add_column("指标", style="cyan")
    table.add_column("数值", style="green", justify="right")
    table.add_row("输入 Tokens", f"{stats['total_input_tokens']:,}")
    table.add_row("输出 Tokens", f"{stats['total_output_tokens']:,}")
    table.add_row("总 Tokens", f"{stats['total_tokens']:,}")
    table.add_row("缓存命中", str(stats["cache_hits"]))
    table.add_row("缓存未命中", str(stats["cache_misses"]))
    console.print(table)


def run_agent_mode(orchestrator: Orchestrator, agent_name: str, input_data: str, interactive: bool = True, **kwargs):
    """Run a single agent and display results."""
    with console.status(f"[bold green]{agent_name} Agent 处理中...", spinner="dots"):
        result = orchestrator.run_single(agent_name, input_data, **kwargs)

    console.print()
    console.print(Panel(Markdown(result), title=f"{agent_name} Agent 输出", border_style="green"))

    # Auto-save in non-interactive mode, prompt in interactive mode
    if interactive:
        if Confirm.ask("是否保存输出到文件", default=True):
            filename = Prompt.ask("文件名", default=f"{agent_name}_output.md")
            path = save_output(result, filename)
            console.print(f"[green]已保存到 {path}[/green]")
    else:
        path = save_output(result, f"{agent_name}_output.md")
        console.print(f"[green]已保存到 {path}[/green]")

    show_usage_stats(orchestrator)


def run_orchestrator_mode(orchestrator: Orchestrator, user_request: str, input_data: str):
    """Run the full orchestrator pipeline."""
    with console.status("[bold green]分析任务中...", spinner="dots"):
        plan = orchestrator.analyze_request(user_request)

    # Show task plan
    console.print()
    console.print(Panel(
        f"[bold]{plan.get('summary', '未知任务')}[/bold]\n\n"
        + "\n".join(f"  {i+1}. [{t['agent']}] {t['description']}"
                    for i, t in enumerate(plan.get("tasks", []))),
        title="任务计划",
        border_style="cyan",
    ))

    if not Confirm.ask("确认执行", default=True):
        return

    # Execute
    results = {}
    for i, task in enumerate(plan.get("tasks", [])):
        agent_name = task["agent"]
        with console.status(f"[bold green]({i+1}/{len(plan['tasks'])}) {agent_name} Agent 处理中...", spinner="dots"):
            try:
                output = orchestrator.run_single(agent_name, input_data)
                results[agent_name] = output
            except Exception as e:
                results[agent_name] = f"错误：{e}"

    # Display results
    console.print()
    for agent_name, output in results.items():
        console.print(Panel(Markdown(output), title=f"{agent_name} Agent 输出", border_style="green"))

    show_usage_stats(orchestrator)


def interactive_mode(orchestrator: Orchestrator):
    """Run interactive CLI."""
    show_banner()

    while True:
        console.print()
        choice = Prompt.ask(
            "[bold cyan]选择模式[/bold cyan]",
            choices=["meeting", "document", "email", "report", "auto", "quit"],
            default="auto",
        )

        if choice == "quit":
            console.print("[yellow]再见！[/yellow]")
            break

        if choice == "auto":
            request = Prompt.ask("[bold]描述你的需求[/bold]")
            file_path = Prompt.ask("[dim]输入文件路径（可选，回车跳过）[/dim]", default="")
            input_data = read_file(file_path) if file_path else request
            run_orchestrator_mode(orchestrator, request, input_data)
        else:
            file_path = Prompt.ask(f"[bold]{choice} Agent — 输入文件路径[/bold]")
            if not Path(file_path).exists():
                console.print(f"[red]文件不存在：{file_path}[/red]")
                continue
            input_data = read_file(file_path)
            extra = {}
            if choice == "email":
                tone = Prompt.ask("语气风格（可选）", default="")
                if tone:
                    extra["tone"] = tone
            run_agent_mode(orchestrator, choice, input_data, **extra)


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(description="Office Agent Hub - 多智能体办公自动化平台")
    parser.add_argument("command", nargs="?", choices=["meeting", "document", "email", "report", "auto"],
                        help="Agent 名称或 'auto' 自动模式")
    parser.add_argument("input_file", nargs="?", help="输入文件路径")
    parser.add_argument("--scenario", "-s", help="场景描述（用于邮件 Agent）")
    parser.add_argument("--tone", "-t", help="语气风格（用于邮件 Agent）")
    parser.add_argument("--output", "-o", help="输出文件路径")

    args = parser.parse_args()
    orchestrator = Orchestrator()

    if args.command is None:
        interactive_mode(orchestrator)
        return

    # Non-interactive mode
    if args.command == "auto":
        if args.scenario:
            input_data = args.scenario
        elif args.input_file:
            input_data = read_file(args.input_file)
        else:
            console.print("[red]请提供输入文件或 --scenario 参数[/red]")
            sys.exit(1)
        run_orchestrator_mode(orchestrator, args.scenario or "分析并处理", input_data)
    else:
        if args.command == "email" and args.scenario:
            input_data = args.scenario
        elif args.input_file:
            input_data = read_file(args.input_file)
        else:
            console.print("[red]请提供输入文件或 --scenario 参数[/red]")
            sys.exit(1)

        kwargs = {}
        if args.tone:
            kwargs["tone"] = args.tone
        run_agent_mode(orchestrator, args.command, input_data, interactive=False, **kwargs)


if __name__ == "__main__":
    main()
