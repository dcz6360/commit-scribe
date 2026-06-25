"""Command-line entry point for commit-scribe."""

from __future__ import annotations

import argparse
import sys
from typing import List, Optional

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

from . import __version__
from .demo import DEMO_MESSAGES, DEMO_PR_DESCRIPTION
from .git_utils import get_staged_diff, install_hook, uninstall_hook
from .llm import LLMError, generate_commit_messages, get_api_key

# All diagnostic / decorative output goes to stderr so that stdout stays
# clean for machine-readable output (commit message / PR markdown), which is
# important for the prepare-commit-msg hook and for shell piping.
console = Console(stderr=True)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="commit-scribe",
        description=(
            "智能 Commit & PR 描述生成器 - 读取暂存 diff，调用 LLM 生成 "
            "Conventional Commits 消息与 PR 描述。"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "示例:\n"
            "  commit-scribe                 生成 3 条 commit 消息 + PR 描述\n"
            "  commit-scribe --demo          演示模式（无需 API Key）\n"
            "  commit-scribe --pr            仅输出 PR 描述 (Markdown)\n"
            "  commit-scribe --install-hook  安装 prepare-commit-msg 钩子\n"
            "  commit-scribe --model gpt-4o   指定模型\n"
            "  commit-scribe --no-copy       不复制到剪贴板\n"
        ),
    )
    parser.add_argument(
        "--pr", action="store_true",
        help="仅生成并输出 PR 描述 (Markdown) 到 stdout",
    )
    parser.add_argument(
        "--install-hook", action="store_true",
        help="在当前 git 仓库安装 prepare-commit-msg 钩子",
    )
    parser.add_argument(
        "--uninstall-hook", action="store_true",
        help="移除已安装的 prepare-commit-msg 钩子",
    )
    parser.add_argument(
        "--model", help="指定使用的模型 (默认读取 COMMIT_SCRIBE_MODEL 或 gpt-4o-mini)",
    )
    parser.add_argument(
        "--quiet", action="store_true",
        help="安静模式：仅向 stdout 输出首选 commit 消息 (供钩子使用)",
    )
    parser.add_argument(
        "--demo", action="store_true",
        help="演示模式：使用内置示例 diff 生成输出，无需 API Key",
    )
    copy = parser.add_mutually_exclusive_group()
    copy.add_argument(
        "--copy", dest="copy", action="store_true",
        help="复制首选消息到剪贴板 (默认开启)",
    )
    copy.add_argument(
        "--no-copy", dest="copy", action="store_false",
        help="不复制消息到剪贴板",
    )
    parser.set_defaults(copy=True)
    parser.add_argument(
        "-V", "--version", action="version",
        version=f"commit-scribe {__version__}",
    )
    return parser


def _copy_to_clipboard(text: str) -> bool:
    """Copy text to clipboard. Returns True on success."""
    try:
        import pyperclip
    except ImportError:
        console.print("[yellow]未安装 pyperclip，已跳过复制剪贴板。[/yellow]")
        return False
    try:
        pyperclip.copy(text)
        return True
    except Exception:
        console.print("[yellow]无法访问剪贴板，已跳过复制。[/yellow]")
        return False


def _render_results(messages: List[str], pr_description: str, copy: bool) -> None:
    """Pretty-print the commit messages and PR description (to stderr)."""
    if messages:
        console.print(Panel.fit("[bold]候选 Commit 消息[/bold]", style="cyan"))
        for idx, msg in enumerate(messages, 1):
            console.print(f"  [bold green]{idx}.[/bold green] {msg}")
        if copy and _copy_to_clipboard(messages[0]):
            console.print("[dim]已复制首选消息到剪贴板[/dim]")
    else:
        console.print("[yellow]未能解析出 commit 消息[/yellow]")
    if pr_description:
        console.print()
        console.print(Panel.fit("[bold]PR 描述[/bold]", style="cyan"))
        console.print(Markdown(pr_description))


def _handle_llm_error(exc: LLMError) -> int:
    """Translate an LLMError into a friendly red message. Returns exit code."""
    msg = str(exc)
    if "missing_api_key" in msg:
        console.print("[red]未配置 API Key，请设置环境变量 COMMIT_SCRIBE_API_KEY[/red]")
    elif "auth_failed" in msg:
        console.print("[red]鉴权失败 (401)，请检查 API Key 是否正确[/red]")
    elif "network" in msg:
        console.print(f"[red]网络请求失败：{msg}[/red]")
    else:
        console.print(f"[red]LLM 调用失败：{msg}[/red]")
    return 1


def run_demo(args: argparse.Namespace) -> int:
    """Show pre-generated output from a sample diff (no API key needed)."""
    console.print("[dim]演示模式：使用内置示例 diff，无需 API Key[/dim]\n")
    messages = DEMO_MESSAGES
    pr_description = DEMO_PR_DESCRIPTION
    if args.quiet:
        sys.stdout.write(messages[0] + "\n")
        sys.stdout.flush()
        return 0
    if args.pr:
        sys.stdout.write(pr_description + "\n")
        sys.stdout.flush()
        return 0
    _render_results(messages, pr_description, args.copy)
    console.print("\n[dim]以上为预生成的演示输出。配置 API Key 后可对真实 diff 生成消息。[/dim]")
    return 0


def run_suggest(args: argparse.Namespace) -> int:
    """Generate commit messages / PR description from the staged diff."""
    if not get_api_key():
        console.print("[red]未配置 API Key。[/red]")
        console.print(
            "请设置环境变量：\n"
            "  export COMMIT_SCRIBE_API_KEY=sk-xxxx    (Linux/macOS)\n"
            "  set COMMIT_SCRIBE_API_KEY=sk-xxxx        (Windows CMD)\n"
            "  $env:COMMIT_SCRIBE_API_KEY='sk-xxxx'     (PowerShell)\n"
            "可选环境变量：COMMIT_SCRIBE_BASE_URL、COMMIT_SCRIBE_MODEL"
        )
        return 1
    diff = get_staged_diff()
    if not diff:
        console.print("[yellow]没有暂存的改动，请先 git add[/yellow]")
        return 1
    try:
        messages, pr_description = generate_commit_messages(diff, args.model)
    except LLMError as exc:
        return _handle_llm_error(exc)
    if args.quiet:
        if messages:
            sys.stdout.write(messages[0] + "\n")
            sys.stdout.flush()
        return 0
    if args.pr:
        sys.stdout.write(pr_description + "\n")
        sys.stdout.flush()
        return 0
    _render_results(messages, pr_description, args.copy)
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    """Program entry point. Returns a process exit code."""
    parser = _build_parser()
    args = parser.parse_args(argv)
    if args.install_hook:
        try:
            path = install_hook()
        except RuntimeError as exc:
            console.print(f"[red]安装钩子失败：{exc}[/red]")
            return 1
        console.print(f"[green]已安装 prepare-commit-msg 钩子：[/green]{path}")
        return 0
    if args.uninstall_hook:
        try:
            removed = uninstall_hook()
        except RuntimeError as exc:
            console.print(f"[red]卸载钩子失败：{exc}[/red]")
            return 1
        if removed:
            console.print("[green]已移除 prepare-commit-msg 钩子[/green]")
        else:
            console.print("[yellow]未找到已安装的钩子[/yellow]")
        return 0
    if args.demo:
        return run_demo(args)
    return run_suggest(args)


if __name__ == "__main__":
    raise SystemExit(main())
