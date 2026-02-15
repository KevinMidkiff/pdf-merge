# PDF Merge Tool

A Python CLI tool to merge multiple PDF files from a folder into a single output file with progress tracking and statistics.

## Features

- Merge multiple PDFs with natural alphanumeric sorting (file1, file2, file10)
- Real-time progress tracking with Rich
- Detailed statistics (processing time, file sizes, page counts)
- Overwrite protection with interactive confirmation
- Graceful error handling (skips corrupted/encrypted PDFs)
- Pure Python with zero external dependencies beyond pypdf

## Installation

### Using uv (recommended)

```bash
# Install dependencies
uv sync

# Run the tool
uv run pdf-merge <folder> <output.pdf>
```

### Using pip

```bash
# Install in development mode
pip install -e .

# Run the tool
pdf-merge <folder> <output.pdf>
```

## Usage

### Basic Usage

```bash
# Merge all PDFs in a folder
pdf-merge documents/ merged.pdf

# Using Python module syntax
python -m pdf_merge documents/ merged.pdf

# With uv
uv run pdf-merge documents/ merged.pdf
```

### Options

```bash
# Overwrite without confirmation
pdf-merge documents/ output.pdf --overwrite

# Show help
pdf-merge --help
```

## Example Output

```
Discovering PDF files...
Found 15 PDF files

Merging PDFs ━━━━━━━━━━━━━━━━━━━━━━━━━━ 100% 0:00:05

                Merge Summary
┏━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┓
┃ Metric               ┃ Value    ┃
┡━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━┩
│ Documents processed  │ 15       │
│ Total pages          │ 247      │
│ Average time per doc │ 0.34s    │
│ Total time           │ 5.12s    │
│ Output file          │ output.pdf │
│ Output size          │ 45.2 MB  │
└──────────────────────┴──────────┘

Success! Merged 15 PDF(s) into output.pdf
```

## Requirements

- Python 3.13+
- pypdf >= 6.7.0
- rich >= 14.1.0

## How It Works

1. Discovers all PDF files in the specified folder
2. Sorts files naturally (file1.pdf, file2.pdf, file10.pdf)
3. Validates each PDF (skips corrupted/encrypted files with warnings)
4. Checks for output file conflicts
5. Merges PDFs with real-time progress display
6. Displays comprehensive statistics

## Error Handling

- **Encrypted PDFs**: Skipped with warning (password required)
- **Corrupted PDFs**: Skipped with warning, processing continues
- **No PDFs found**: Clear error message, exit code 1
- **Permission errors**: Descriptive error with suggestions
- **Output file exists**: Interactive confirmation (unless `--overwrite` flag used)

## Development

```bash
# Install with uv
uv sync

# Run in development
uv run pdf-merge test_folder/ output.pdf

# Or use Python directly
python -m pdf_merge test_folder/ output.pdf
```

## License

MIT
