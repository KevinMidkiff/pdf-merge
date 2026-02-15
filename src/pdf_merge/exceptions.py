"""Custom exceptions for PDF merge operations."""


class PDFMergeError(Exception):
    """Base exception for PDF merge operations."""
    pass


class InvalidPDFError(PDFMergeError):
    """Raised when a PDF file is corrupted or invalid."""
    pass


class NoFilesFoundError(PDFMergeError):
    """Raised when no PDF files are found in the specified folder."""
    pass


class OutputFileExistsError(PDFMergeError):
    """Raised when output file exists and overwrite is not confirmed."""
    pass
