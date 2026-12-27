# Parquet Viewer

A lightweight web-based Parquet file viewer with lazy evaluation and polars-powered query engine.

## Features

- **File Tree Explorer** - Browse directories and select `.parquet` files
- **Native File Picker** - Click "Browse" to open OS file dialog
- **Lazy Preview** - Shows first 20 rows without loading entire file
- **Query Engine** - Execute polars expressions with automatic memory warnings
- **Performance Metrics** - Status bar shows execution time and memory usage
- **Dark/Light Theme** - macOS-style UI with Catppuccin Mocha and Apple system colors
- **Lightweight EXE** - Only 10MB, uses your existing Python installation

## Quick Start

### Windows (Using EXE)

**Requirements:**
- Python 3.10+ with polars installed (`pip install polars`)

**Setup:**
1. Download `ParquetViewer.exe`, `server.py`, and `index.html` from [Releases](https://github.com/HuTaoJiaZiAckerman/parquet-viewer/releases)
2. Put all three files in the **same directory**
3. Double-click `ParquetViewer.exe`
4. First launch: Select your `python.exe` that has polars installed
5. Browser opens automatically at http://localhost:8765
6. Click "Browse" to select a directory containing `.parquet` files
7. Click a file to preview, then use the query editor below

**Note:** Python path is saved for future launches. You only need to select it once.

### From Source (Development)

```bash
# Clone repository
git clone https://github.com/HuTaoJiaZiAckerman/parquet-viewer.git
cd parquet-viewer

# Install dependencies
pip install polars

# Run server
python server.py

# Open browser
# http://localhost:8765
```

### Build EXE from Source

```bash
# Install PyInstaller
pip install pyinstaller

# Build lightweight executable (~10MB, no Python bundled)
pyinstaller --onefile --windowed --name ParquetViewer launcher.py

# Executable will be in dist/ParquetViewer.exe
# Distribute with server.py and index.html in the same directory
```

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
| `Esc` | Clear editor |

## Status Bar

The bottom status bar displays real-time performance metrics:

- **File name** - Currently selected parquet file
- **Rows** - Number of rows in the result
- **Time** - Query execution time (milliseconds or seconds)
- **Memory** - Estimated memory usage of the result DataFrame

These metrics help you understand the performance of your queries and optimize accordingly.

## Project Structure

```
parquet-viewer/
├── ParquetViewer.exe   # Lightweight launcher (10MB)
├── server.py           # Python backend (polars + http.server)
├── index.html          # Frontend (macOS-style UI)
├── launcher.py         # EXE source code
├── start.bat           # Windows batch launcher (for development)
└── README.md           # This file
```

**Important:** `ParquetViewer.exe`, `server.py`, and `index.html` must be in the **same directory**.

## Requirements

- **Python 3.10+** with polars installed (`pip install polars`)
- **tkinter** (for file picker, included with Python)
- **Windows 10/11**

### Python Path Configuration

On first launch, `ParquetViewer.exe` will ask you to select your `python.exe` that has polars installed. The path is saved to `parquet_viewer_config.json` for future launches.

To change Python path, delete `parquet_viewer_config.json` and restart the exe.

## License

MITNC (MIT No Claude) - See [LICENSE](LICENSE) for details.

This project is licensed under the MIT License with an additional restriction:
the code shall not be used to train, fine-tune, or develop any AI/ML models.

## Screenshots

![Parquet Viewer](https://via.placeholder.com/800x600?text=Parquet+Viewer+Screenshot)
