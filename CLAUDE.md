# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

PDF Merge Tool - A Python CLI tool to merge multiple PDF files from a folder into a single output file with progress tracking and statistics.

## Build System & Package Management

- **Build backend**: hatchling (defined in pyproject.toml)
- **Package manager**: uv (recommended)
- **Python version**: 3.13+
- **Package layout**: src/pdf_merge/ (src layout, not flat)

## Development Commands

```bash
# Install dependencies
uv sync

# Run the tool (three equivalent methods)
uv run pdf-merge <folder> <output.pdf>
python -m pdf_merge <folder> <output.pdf>
pdf-merge <folder> <output.pdf>  # After installation

# Run with overwrite flag
uv run pdf-merge <folder> <output.pdf> --overwrite
```

## Architecture Overview

The application follows a modular CLI architecture with clear separation of concerns:

### Execution Flow
1. **CLI Parsing** (`cli.py`) → validates arguments, ensures folder exists, adds .pdf extension
2. **File Discovery** (`file_utils.py`) → finds PDFs, sorts using natural sort (file1, file2, file10)
3. **Validation** (`file_utils.py`) → validates each PDF using pypdf.PdfReader
4. **Overwrite Check** (`file_utils.py`) → prompts user if output exists (unless --overwrite)
5. **Merge Loop** (`__main__.py` + `merger.py`) → processes files with progress tracking
6. **Statistics** (`progress.py`) → displays Rich table with timing and file info

### Key Design Patterns

**Error Handling Philosophy**: Fail-safe during merge loop
- Invalid/encrypted PDFs are skipped with warnings, not fatal errors
- Only validation errors (bad folder path, no PDFs found) cause immediate exit
- The merge continues even if individual files fail
- All errors are collected in `merger.stats["errors"]` for end-of-run reporting

**Natural Sorting Implementation**:
```python
# In file_utils.py:natural_sort_key()
# Uses regex split on digits to ensure file1.pdf < file2.pdf < file10.pdf
# This is critical for user expectations - do not change to simple alphabetical sort
```

**Progress Tracking Architecture**:
- `MergeProgressTracker` wraps Rich's Progress as a context manager
- Timing is tracked via `start_time`/`end_time` in the tracker
- Main loop calls `tracker.update(file_name)` for each file
- Elapsed time is calculated after context exit and passed to summary display

**Statistics Collection**:
- `PDFMerger.stats` dictionary tracks: total_files, successful_files, failed_files, total_pages, errors
- Stats are updated during `add_pdf()` method calls
- `__main__.py` accesses stats after merge to check if any files succeeded
- `display_summary_table()` formats stats using Rich tables

### Module Responsibilities

- **exceptions.py**: Custom exception hierarchy (PDFMergeError, InvalidPDFError, NoFilesFoundError, OutputFileExistsError)
- **cli.py**: argparse setup, folder/file validation, auto-add .pdf extension
- **file_utils.py**: File discovery, natural sorting, PDF validation via pypdf, overwrite prompts
- **merger.py**: PDFMerger class wraps pypdf.PdfWriter, tracks stats, handles page-by-page merging
- **progress.py**: MergeProgressTracker (timing + Rich progress bar) + display_summary_table (Rich table formatting)
- **__main__.py**: Orchestration layer, connects all modules, defines main() entry point

## Dependencies

- **pypdf** (>=6.7.0): Core PDF manipulation (PdfReader, PdfWriter)
- **rich** (>=14.1.0): Terminal UI (Progress, Table, Console, Confirm prompts)

Both are pure Python with no external system dependencies.

## Entry Points

The `[project.scripts]` section in pyproject.toml defines:
```toml
pdf-merge = "pdf_merge.__main__:main"
```

This creates the `pdf-merge` command after installation. The `__main__.py` also supports `python -m pdf_merge`.

## Error Handling Strategy

**Three-tier error handling**:
1. **Pre-flight validation** (cli.py): Bad folder path, folder doesn't exist → argparse.error()
2. **Discovery errors** (file_utils.py): No PDFs found → NoFilesFoundError → exit(1)
3. **Processing errors** (__main__.py): Individual PDF failures → log warning, continue, collect in stats

**Exit codes**:
- 0: Success
- 1: Error (no files found, all files failed, output write error)
- 2: Invalid arguments (argparse)
- 130: Keyboard interrupt (SIGINT)

## Testing Strategy

Create test PDFs using pypdf:
```python
from pypdf import PdfWriter
writer = PdfWriter()
writer.add_blank_page(width=612, height=792)
with open('test.pdf', 'wb') as f:
    writer.write(f)
```

Test scenarios:
- Natural sorting: Create file1.pdf, file2.pdf, file10.pdf → verify merge order
- Overwrite protection: Run twice on same output, verify prompt
- Empty folder: Verify NoFilesFoundError
- Non-existent folder: Verify argparse error
