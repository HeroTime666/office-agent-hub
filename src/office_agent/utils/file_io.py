"""File I/O utilities."""

from pathlib import Path
from typing import Optional


def read_file(path: str) -> str:
    """Read text content from a file."""
    return Path(path).read_text(encoding="utf-8")


def write_file(path: str, content: str) -> Path:
    """Write text content to a file, creating parent dirs if needed."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    return p


def read_prompt(name: str) -> str:
    """Read a prompt template from the prompts directory."""
    prompt_dir = Path(__file__).parent.parent / "prompts"
    return (prompt_dir / f"{name}.txt").read_text(encoding="utf-8")


def save_output(content: str, filename: str, output_dir: str = "output") -> Path:
    """Save agent output to a markdown file."""
    return write_file(f"{output_dir}/{filename}", content)
