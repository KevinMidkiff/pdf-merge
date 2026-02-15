"""Core PDF merging logic."""

from pathlib import Path
from typing import Dict

from pypdf import PdfWriter, PdfReader


class PDFMerger:
    """Handles PDF merging operations using pypdf."""

    def __init__(self):
        """Initialize the PDF merger."""
        self.writer = PdfWriter()
        self.stats = {
            "total_files": 0,
            "successful_files": 0,
            "failed_files": 0,
            "total_pages": 0,
            "errors": []
        }

    def add_pdf(self, file_path: Path) -> bool:
        """Add a PDF file to the merger.

        Args:
            file_path: Path to PDF file

        Returns:
            True if successful, False if failed
        """
        self.stats["total_files"] += 1

        try:
            reader = PdfReader(file_path)
            page_count = len(reader.pages)

            # Add all pages from the PDF
            for page in reader.pages:
                self.writer.add_page(page)

            self.stats["successful_files"] += 1
            self.stats["total_pages"] += page_count
            return True

        except Exception as e:
            self.stats["failed_files"] += 1
            error_msg = f"{file_path.name}: {str(e)}"
            self.stats["errors"].append(error_msg)
            return False

    def save(self, output_path: Path) -> None:
        """Write the merged PDF to disk.

        Args:
            output_path: Path to output file

        Raises:
            Exception: If writing fails
        """
        with open(output_path, "wb") as output_file:
            self.writer.write(output_file)

    def get_statistics(self) -> Dict:
        """Return merge statistics.

        Returns:
            Dictionary containing merge statistics
        """
        return self.stats.copy()
