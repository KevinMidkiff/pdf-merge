"""Main entry point for PDF merge tool."""

import sys
from pathlib import Path

from rich.console import Console

from .cli import parse_arguments
from .exceptions import PDFMergeError, NoFilesFoundError, InvalidPDFError
from .file_utils import (
    find_pdf_files,
    validate_pdf_file,
    check_output_file_exists,
    prompt_overwrite_confirmation
)
from .merger import PDFMerger
from .progress import MergeProgressTracker, display_summary_table

console = Console()


def main():
    """Main application entry point."""
    try:
        # Parse command-line arguments
        args = parse_arguments()
        folder_path: Path = args.folder_path
        output_path: Path = args.output_file
        overwrite_flag: bool = args.overwrite

        # Discover PDF files
        console.print("[bold]Discovering PDF files...[/bold]")
        pdf_files = find_pdf_files(folder_path)
        console.print(f"[green]Found {len(pdf_files)} PDF file(s)[/green]\n")

        # Check output file existence
        if check_output_file_exists(output_path):
            if not overwrite_flag:
                if not prompt_overwrite_confirmation(output_path):
                    console.print("[yellow]Operation cancelled.[/yellow]")
                    sys.exit(0)

        # Initialize merger
        merger = PDFMerger()

        # Process PDFs with progress tracking
        with MergeProgressTracker(len(pdf_files)) as tracker:
            for pdf_file in pdf_files:
                tracker.update(pdf_file.name)

                # Validate and add PDF
                try:
                    validate_pdf_file(pdf_file)
                    merger.add_pdf(pdf_file)
                except InvalidPDFError as e:
                    # Log warning but continue
                    console.print(f"\n[yellow]Warning: {e}[/yellow]")
                    merger.stats["failed_files"] += 1
                    merger.stats["errors"].append(str(e))
                except Exception as e:
                    # Unexpected error - log and continue
                    error_msg = f"{pdf_file.name}: {str(e)}"
                    console.print(f"\n[yellow]Warning: {error_msg}[/yellow]")
                    merger.stats["failed_files"] += 1
                    merger.stats["errors"].append(error_msg)

            elapsed_time = tracker.get_elapsed_time()

        # Check if any files were successfully processed
        stats = merger.get_statistics()
        if stats["successful_files"] == 0:
            console.print("\n[bold red]Error: No valid PDF files could be processed.[/bold red]")
            sys.exit(1)

        # Save merged PDF
        console.print("\n[bold]Saving merged PDF...[/bold]")
        try:
            merger.save(output_path)
        except Exception as e:
            console.print(f"\n[bold red]Error saving output file: {e}[/bold red]")
            console.print("[yellow]Suggestion: Check write permissions and available disk space.[/yellow]")
            sys.exit(1)

        # Display summary
        display_summary_table(stats, output_path, elapsed_time)

        # Success message
        console.print(f"\n[bold green]Success![/bold green] Merged {stats['successful_files']} PDF(s) into {output_path}")

    except NoFilesFoundError as e:
        console.print(f"\n[bold red]Error:[/bold red] {e}")
        sys.exit(1)
    except PDFMergeError as e:
        console.print(f"\n[bold red]Error:[/bold red] {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        console.print("\n\n[yellow]Operation cancelled by user.[/yellow]")
        sys.exit(130)
    except Exception as e:
        console.print(f"\n[bold red]Unexpected error:[/bold red] {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
