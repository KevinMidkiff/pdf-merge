"""File utilities for PDF discovery, validation, and sorting."""

import re
from pathlib import Path
from typing import List

from pypdf import PdfReader
from rich.console import Console
from rich.prompt import Confirm

from .exceptions import InvalidPDFError, NoFilesFoundError

console = Console()


def natural_sort_key(path: Path) -> List:
    """Generate a natural sorting key for filenames.

    This ensures files are sorted like: file1.pdf, file2.pdf, file10.pdf
    instead of: file1.pdf, file10.pdf, file2.pdf

    Args:
        path: Path object to generate key for

    Returns:
        List of strings and integers for sorting
    """
    return [
        int(text) if text.isdigit() else text.lower()
        for text in re.split(r'(\d+)', path.name)
    ]


def find_pdf_files(folder_path: Path) -> List[Path]:
    """Discover all PDF files in the folder and sort them alphanumerically.

    Args:
        folder_path: Path to folder containing PDFs

    Returns:
        List of Path objects sorted naturally

    Raises:
        NoFilesFoundError: If no PDF files are found
    """
    # Find all PDF files (case-insensitive)
    pdf_files = list(folder_path.glob("*.pdf")) + list(folder_path.glob("*.PDF"))

    # Remove duplicates (in case both .pdf and .PDF exist)
    pdf_files = list(set(pdf_files))

    if not pdf_files:
        raise NoFilesFoundError(f"No PDF files found in {folder_path}")

    # Sort using natural sorting
    pdf_files.sort(key=natural_sort_key)

    return pdf_files


def validate_pdf_file(file_path: Path) -> bool:
    """Check if a file is a valid PDF.

    Args:
        file_path: Path to PDF file

    Returns:
        True if valid, False otherwise

    Raises:
        InvalidPDFError: If PDF is corrupted or invalid
    """
    try:
        reader = PdfReader(file_path)
        # Try to access pages to ensure PDF is readable
        _ = len(reader.pages)
        return True
    except Exception as e:
        # Check for common error types
        if "encrypted" in str(e).lower() or "password" in str(e).lower():
            raise InvalidPDFError(f"Encrypted PDF (password required): {file_path.name}")
        else:
            raise InvalidPDFError(f"Corrupted or invalid PDF: {file_path.name} - {str(e)}")


def check_output_file_exists(output_path: Path) -> bool:
    """Check if output file exists.

    Args:
        output_path: Path to output file

    Returns:
        True if file exists, False otherwise
    """
    return output_path.exists()


def prompt_overwrite_confirmation(output_path: Path) -> bool:
    """Prompt user to confirm overwriting existing file.

    Args:
        output_path: Path to output file

    Returns:
        True if user confirms, False otherwise
    """
    return Confirm.ask(
        f"[yellow]File '{output_path}' already exists. Overwrite?[/yellow]",
        default=False
    )
