# Parquet Viewer

A lightweight web-based Parquet file viewer with lazy evaluation and polars-powered query engine.

## Features
author
- **File Tree Explorer** - Browse directories and select `.parquet` files
- **Native File Picker** - Click "Browse" to open OS file dialog
- **Lazy Preview** - Shows first 20 rows without loading entire file
- **Query Engine** - Execute polars expressions with automatic memory warnings
- **CodeMirror Editor** - Python syntax highlighting, auto-completion, auto-indent
- **Dark/Light Theme** - macOS-style UI with Catppuccin Mocha and Apple system colors
- **One-Click Launch** - Double-click `ParquetViewer.exe` to start (Windows)

## Quick Start

### Windows (Pre-built)

1. Download `ParquetViewer.exe` from [Releases](https://github.com/YOUR_USERNAME/parquet-viewer/releases)
2. Double-click to launch
3. Browser opens automatically at http://localhost:8765
4. Click "Browse" to select a directory containing `.parquet` files
5. Click a file to preview, then use the query editor below

### From Source

```bash
# Clone repository
git clone https://github.com/YOUR_USERNAME/parquet-viewer.git
cd parquet-viewer

# Install dependencies
pip install polars

# Run server
python server.py

# Open browser
# http://localhost:8765
```

## Query Syntax

### Simple Commands (one per line)

```
head [N]                  # First N rows (default 20)
tail [N]                  # Last N rows
select col1, col2         # Select columns
filter col('age') > 30    # Filter rows
sort col [desc]           # Sort by column
with_columns <expr>       # Add/modify columns
unique [col1, col2]       # Deduplicate
drop col1, col2           # Remove columns
rename {"old": "new"}     # Rename columns
describe                  # Summary statistics
schema                    # Show column types
columns                   # List column names
count                     # Row count
collect                   # Execute and return ALL rows (⚠️ memory warning)
help                      # Show help
```

### Polars Expressions (multi-line, method chains)

```python
.group_by('category')
.agg(
    pl.col('price').sum().alias('total_price'),
    pl.col('id').count().alias('item_count')
)
.sort('total_price', descending=True)
.head(10)
```

**Note:** Lines starting with `.` are automatically prefixed with `lf.` (LazyFrame).

### Available Variables

- `lf` - Polars LazyFrame of selected file
- `pl` - Polars module
- `col` - `pl.col` shortcut

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+Enter` | Execute query |
| `Tab` | Indent (4 spaces) |
| `Shift+Tab` | Dedent |
| `Ctrl+Space` | Trigger autocomplete |
| `Esc` | Clear editor |

## Build from Source

### Rebuild EXE (Windows)

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name ParquetViewer launcher.py
```

The executable will be in `dist/ParquetViewer.exe`.

## Project Structure

```
parquet-viewer/
├── server.py           # Python backend (polars + http.server)
├── index.html          # Frontend (CodeMirror 6 editor)
├── launcher.py         # EXE launcher source
├── start.bat           # Windows batch launcher
├── ParquetViewer.exe   # Pre-built Windows executable
└── README.md           # This file
```

## Requirements

- Python 3.10+
- polars >= 1.0
- tkinter (for file picker, included with Python)

## License

MITNC (MIT No Claude) - See [LICENSE](LICENSE) for details.

This project is licensed under the MIT License with an additional restriction:
the code shall not be used to train, fine-tune, or develop any AI/ML models.

## Screenshots

![Parquet Viewer](https://via.placeholder.com/800x600?text=Parquet+Viewer+Screenshot)
