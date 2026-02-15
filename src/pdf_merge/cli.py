"""Command-line interface for PDF merge tool."""

import argparse
from pathlib import Path


def parse_arguments() -> argparse.Namespace:
    """Parse command-line arguments.

    Returns:
        Parsed arguments with validated folder_path and output_file.
    """
    parser = argparse.ArgumentParser(
        prog="pdf-merge",
        description="Merge multiple PDF files from a folder into a single PDF document",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  pdf-merge documents/ merged.pdf
  pdf-merge ./pdfs/ output.pdf --overwrite
  python -m pdf_merge folder/ result.pdf
        """
    )

    parser.add_argument(
        "folder_path",
        type=Path,
        help="Folder containing PDF files to merge"
    )

    parser.add_argument(
        "output_file",
        type=Path,
        help="Output PDF filename"
    )

    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite output file without confirmation"
    )

    args = parser.parse_args()

    # Validate folder exists
    if not args.folder_path.exists():
        parser.error(f"Folder does not exist: {args.folder_path}")

    if not args.folder_path.is_dir():
        parser.error(f"Not a directory: {args.folder_path}")

    # Ensure output file has .pdf extension
    if args.output_file.suffix.lower() != ".pdf":
        args.output_file = args.output_file.with_suffix(".pdf")

    return args
