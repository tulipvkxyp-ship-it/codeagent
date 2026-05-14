"""
Main entry point for CodeAgent CLI.
"""

import sys
from pathlib import Path
from typing import Optional

import click
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from codeagent.config import Config
from codeagent.orchestrator import Orchestrator

console = Console()


def print_banner():
    """Print the CodeAgent banner."""
    banner = """
 ██████╗ ██████╗ ██████╗ ███████╗ █████╗  ██████╗ ███████╗███╗   ██╗████████╗
██╔════╝██╔═══██╗██╔══██╗██╔════╝██╔══██╗██╔════╝ ██╔════╝████╗  ██║╚══██╔══╝
██║     ██║   ██║██║  ██║█████╗  ███████║██║  ███╗█████╗  ██╔██╗ ██║   ██║
██║     ██║   ██║██║  ██║██╔══╝  ██╔══██║██║   ██║██╔══╝  ██║╚██╗██║   ██║
╚██████╗╚██████╔╝██████╔╝███████╗██║  ██║╚██████╔╝███████╗██║ ╚████║   ██║
 ╚═════╝ ╚═════╝ ╚═════╝ ╚══════╝╚═╝  ╚═╝ ╚═════╝ ╚══════╝╚═╝  ╚═══╝   ╚═╝
    """
    console.print(Text(banner, style="bold cyan"))
    console.print(
        Panel(
            "[bold white]AI-Driven Code Review & Refactoring System[/]\n"
            "[dim]Multi-Agent Collaboration • Long-Chain Reasoning • Closed-Loop Verification[/]",
            border_style="cyan",
        )
    )


@click.group()
@click.version_option(version="0.1.0", prog_name="CodeAgent")
def cli():
    """CodeAgent - AI-driven automated code review and refactoring system."""
    pass


@cli.command()
@click.option("--path", "-p", required=True, help="Path to the codebase to analyze")
@click.option("--config", "-c", default=None, help="Path to config file")
@click.option("--output", "-o", default="./reports", help="Output directory for reports")
@click.option("--format", "-f", "report_format", default="markdown", help="Report format: markdown, json, html")
@click.option("--verbose", "-v", is_flag=True, help="Verbose output")
def analyze(path: str, config: Optional[str], output: str, report_format: str, verbose: bool):
    """Analyze a codebase and generate a review report."""
    print_banner()

    codebase_path = Path(path).resolve()
    if not codebase_path.exists():
        console.print(f"[red]Error: Path '{path}' does not exist[/]")
        sys.exit(1)

    console.print(f"\n[bold]Analyzing codebase:[/] {codebase_path}\n")

    # Load configuration
    cfg = Config.from_env(config)
    cfg.output.output_dir = output
    cfg.output.report_format = report_format

    # Create orchestrator and run analysis
    orchestrator = Orchestrator(cfg)

    try:
        result = orchestrator.run(codebase_path, verbose=verbose)

        console.print("\n[bold green]✓ Analysis Complete![/]\n")
        console.print(f"[bold]Report saved to:[/] {result.report_path}")
        console.print(f"[bold]Issues found:[/] {result.total_issues}")
        console.print(f"[bold]Refactoring suggestions:[/] {result.total_suggestions}")
        console.print(f"[bold]Tests validated:[/] {result.tests_passed}/{result.total_tests}")

    except Exception as e:
        console.print(f"\n[red]Error during analysis: {e}[/]")
        if verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


@cli.command()
@click.option("--path", "-p", required=True, help="Path to the codebase to scan")
@click.option("--verbose", "-v", is_flag=True, help="Verbose output")
def scan(path: str, verbose: bool):
    """Scan codebase for technical debt and code smells."""
    print_banner()

    codebase_path = Path(path).resolve()
    if not codebase_path.exists():
        console.print(f"[red]Error: Path '{path}' does not exist[/]")
        sys.exit(1)

    console.print(f"\n[bold]Scanning codebase:[/] {codebase_path}\n")

    cfg = Config.from_env()
    orchestrator = Orchestrator(cfg)

    try:
        result = orchestrator.scan_only(codebase_path, verbose=verbose)
        console.print(f"\n[bold green]✓ Scan Complete![/]")
        console.print(f"[bold]Issues found:[/] {result.total_issues}")
    except Exception as e:
        console.print(f"\n[red]Error during scan: {e}[/]")
        if verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


@cli.command()
@click.option("--path", "-p", required=True, help="Path to the codebase to refactor")
@click.option("--dry-run", is_flag=True, help="Show refactoring plan without applying changes")
@click.option("--verbose", "-v", is_flag=True, help="Verbose output")
def refactor(path: str, dry_run: bool, verbose: bool):
    """Refactor codebase based on analysis."""
    print_banner()

    codebase_path = Path(path).resolve()
    if not codebase_path.exists():
        console.print(f"[red]Error: Path '{path}' does not exist[/]")
        sys.exit(1)

    console.print(f"\n[bold]Refactoring codebase:[/] {codebase_path}\n")

    cfg = Config.from_env()
    orchestrator = Orchestrator(cfg)

    try:
        result = orchestrator.refactor_only(codebase_path, dry_run=dry_run, verbose=verbose)
        console.print(f"\n[bold green]✓ Refactoring Complete![/]")
        console.print(f"[bold]Files modified:[/] {result.files_modified}")
        console.print(f"[bold]Tests passed:[/] {result.tests_passed}/{result.total_tests}")
    except Exception as e:
        console.print(f"\n[red]Error during refactoring: {e}[/]")
        if verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


@cli.command()
def version():
    """Show CodeAgent version."""
    console.print("[bold cyan]CodeAgent[/] version [bold]0.1.0[/]")


if __name__ == "__main__":
    cli()
