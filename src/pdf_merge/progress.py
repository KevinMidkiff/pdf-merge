"""Progress tracking and display using Rich."""

import time
from pathlib import Path
from typing import Dict

from rich.console import Console
from rich.progress import (
    Progress,
    TextColumn,
    BarColumn,
    TaskProgressColumn,
    TimeElapsedColumn,
    TimeRemainingColumn
)
from rich.table import Table

console = Console()


class MergeProgressTracker:
    """Track and display merge progress with Rich."""

    def __init__(self, total_files: int):
        """Initialize progress tracker.

        Args:
            total_files: Total number of files to process
        """
        self.total_files = total_files
        self.start_time = None
        self.end_time = None
        self.progress = None
        self.task_id = None

    def __enter__(self):
        """Start progress tracking."""
        self.start_time = time.time()
        self.progress = Progress(
            TextColumn("[bold blue]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            TimeElapsedColumn(),
            TimeRemainingColumn(),
            console=console
        )
        self.progress.__enter__()
        self.task_id = self.progress.add_task(
            "Merging PDFs",
            total=self.total_files
        )
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Stop progress tracking."""
        self.end_time = time.time()
        self.progress.__exit__(exc_type, exc_val, exc_tb)
        return False

    def update(self, file_name: str):
        """Update progress for current file.

        Args:
            file_name: Name of file being processed
        """
        if self.progress and self.task_id is not None:
            self.progress.update(
                self.task_id,
                description=f"[bold blue]Merging: {file_name}",
                advance=1
            )

    def get_elapsed_time(self) -> float:
        """Get total elapsed time.

        Returns:
            Elapsed time in seconds
        """
        if self.start_time and self.end_time:
            return self.end_time - self.start_time
        return 0.0


def display_summary_table(stats: Dict, output_path: Path, elapsed_time: float):
    """Display summary table with merge statistics.

    Args:
        stats: Statistics dictionary from PDFMerger
        output_path: Path to output file
        elapsed_time: Total time elapsed in seconds
    """
    table = Table(title="\n[bold green]Merge Summary[/bold green]", show_header=True)
    table.add_column("Metric", style="cyan", no_wrap=True)
    table.add_column("Value", style="magenta")

    # Calculate average time per document
    avg_time = elapsed_time / stats["successful_files"] if stats["successful_files"] > 0 else 0

    # Get output file size
    output_size = output_path.stat().st_size if output_path.exists() else 0
    size_mb = output_size / (1024 * 1024)

    # Add rows
    table.add_row("Documents processed", str(stats["successful_files"]))

    if stats["failed_files"] > 0:
        table.add_row("Failed documents", f"[red]{stats['failed_files']}[/red]")

    table.add_row("Total pages", str(stats["total_pages"]))
    table.add_row("Average time per doc", f"{avg_time:.2f}s")
    table.add_row("Total time", f"{elapsed_time:.2f}s")
    table.add_row("Output file", str(output_path.name))
    table.add_row("Output size", f"{size_mb:.2f} MB")

    console.print(table)

    # Display errors if any
    if stats["errors"]:
        console.print("\n[bold red]Errors:[/bold red]")
        for error in stats["errors"]:
            console.print(f"  [red]•[/red] {error}")
