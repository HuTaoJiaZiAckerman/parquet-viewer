# Parquet Viewer

A lightweight web-based Parquet file viewer with lazy evaluation and polars-powered query engine.

## Features

- **File Tree Explorer** - Browse directories and select `.parquet` files
- **Native File Picker** - Click "Browse" to open OS file dialog
- **Lazy Preview** - Shows first 20 rows without loading entire file
- **Query Engine** - Execute polars expressions with automatic memory warnings
- **CodeMirror Editor** - Python syntax highlighting, auto-completion, auto-indent
- **Dark/Light Theme** - macOS-style UI with Catppuccin Mocha and Apple system colors
- **Standalone EXE** - No Python installation required (Windows)

## Quick Start

### Windows (Standalone EXE)

**No Python required!** The executable includes everything (Python + polars + server).

1. Download `ParquetViewer.exe` from [Releases](https://github.com/HuTaoJiaZiAckerman/parquet-viewer/releases)
2. Double-click to launch
3. Browser opens automatically at http://localhost:8765
4. Click "Browse" to select a directory containing `.parquet` files
5. Click a file to preview, then use the query editor below

**Note:** First launch may take a few seconds as the embedded server starts.

### From Source (Development)

```bash
# Clone repository
git clone https://github.com/HuTaoJiaZiAckerman/parquet-viewer.git
cd parquet-viewer

# Install dependencies
pip install polars

# Run server
python launcher.py

# Open browser
# http://localhost:8765
```

### Build EXE from Source

```bash
# Install PyInstaller
pip install pyinstaller

# Build standalone executable (includes polars ~230MB)
pyinstaller --onefile --windowed --add-data "index.html;." --name ParquetViewer launcher.py

# Executable will be in dist/ParquetViewer.exe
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

## Project Structure

```
parquet-viewer/
├── launcher.py         # Standalone launcher (server + UI embedded)
├── index.html          # Frontend (CodeMirror 6 editor)
├── ParquetViewer.exe   # Pre-built Windows executable (230MB)
├── start.bat           # Windows batch launcher (for development)
└── README.md           # This file
```

## Requirements

### For EXE users:
- Windows 10/11
- No Python installation needed

### For development:
- Python 3.10+
- polars >= 1.0
- tkinter (for file picker, included with Python)

## License

MITNC (MIT No Claude) - See [LICENSE](LICENSE) for details.

This project is licensed under the MIT License with an additional restriction:
the code shall not be used to train, fine-tune, or develop any AI/ML models.

## Screenshots

![Parquet Viewer](https://via.placeholder.com/800x600?text=Parquet+Viewer+Screenshot)
