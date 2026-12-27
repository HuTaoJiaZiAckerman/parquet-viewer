import http.server
import json
import os
import sys
import time
import urllib.parse
import threading

PORT = 8765
PYTHON = sys.executable

try:
    import polars as pl
except ImportError:
    print("polars not installed. Run:")
    print(f'  & "{PYTHON}" -m pip install polars')
    sys.exit(1)


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        '': 'application/octet-stream',
        '.html': 'text/html; charset=utf-8',
        '.js': 'application/javascript; charset=utf-8',
        '.mjs': 'application/javascript; charset=utf-8',
        '.css': 'text/css; charset=utf-8',
        '.json': 'application/json; charset=utf-8',
        '.png': 'image/png',
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.gif': 'image/gif',
        '.svg': 'image/svg+xml',
        '.ico': 'image/x-icon',
        '.woff': 'font/woff',
        '.woff2': 'font/woff2',
        '.ttf': 'font/ttf',
        '.eot': 'application/vnd.ms-fontobject',
    }

    def do_OPTIONS(self):
        self.send_response(200)
        self._cors()
        self.end_headers()

    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False, default=str).encode("utf-8")
        self.send_response(status)
        self._cors()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)

    def _read_body(self):
        return json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/tree":
            self._handle_tree(parsed)
        elif parsed.path == "/api/preview":
            self._handle_preview(parsed)
        elif parsed.path == "/api/pick-folder":
            self._handle_pick_folder()
        elif parsed.path == "/api/pick-file":
            self._handle_pick_file()
        elif parsed.path == "/api/stop":
            self._handle_stop()
        elif parsed.path == "/":
            self._serve_file("index.html")
        else:
            p = parsed.path.lstrip("/")
            if os.path.isfile(p):
                self._serve_file(p)
            else:
                self.send_error(404)

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/query":
            self._handle_query()
        else:
            self.send_error(404)

    def _serve_file(self, filename):
        try:
            with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), filename), "rb") as f:
                content = f.read()
            self.send_response(200)
            _, ext = os.path.splitext(filename)
            ct = self.extensions_map.get(ext, self.extensions_map[''])
            self.send_header("Content-Type", ct)
            self.send_header("Content-Length", len(content))
            self.end_headers()
            self.wfile.write(content)
        except FileNotFoundError:
            self.send_error(404)

    def _handle_tree(self, parsed):
        params = urllib.parse.parse_qs(parsed.query)
        root = params.get("path", [os.path.expanduser("~")])[0]
        depth = int(params.get("depth", ["1"])[0])
        if not os.path.isdir(root):
            return self._json({"error": f"Not a directory: {root}"}, 400)
        self._json(_build_tree(root, depth))

    def _handle_pick_folder(self):
        result = {"path": None}
        def _pick():
            import tkinter as tk
            from tkinter import filedialog
            root = tk.Tk()
            root.withdraw()
            root.attributes("-topmost", True)
            result["path"] = filedialog.askdirectory(title="Select Root Directory")
            root.destroy()
        t = threading.Thread(target=_pick)
        t.start()
        t.join(timeout=120)
        if result["path"]:
            self._json({"path": result["path"]})
        else:
            self._json({"path": None})

    def _handle_pick_file(self):
        result = {"path": None}
        def _pick():
            import tkinter as tk
            from tkinter import filedialog
            root = tk.Tk()
            root.withdraw()
            root.attributes("-topmost", True)
            result["path"] = filedialog.askopenfilename(
                title="Select Parquet File",
                filetypes=[("Parquet files", "*.parquet *.parq *.pq"), ("All files", "*.*")]
            )
            root.destroy()
        t = threading.Thread(target=_pick)
        t.start()
        t.join(timeout=120)
        if result["path"]:
            self._json({"path": result["path"]})
        else:
            self._json({"path": None})

    def _handle_stop(self):
        self._json({"message": "Server shutting down"})
        def _do_stop():
            import time
            time.sleep(0.5)
            sys.exit(0)
        threading.Thread(target=_do_stop, daemon=True).start()

    def _handle_preview(self, parsed):
        params = urllib.parse.parse_qs(parsed.query)
        path = params.get("path", [None])[0]
        n = int(params.get("n", ["20"])[0])
        if not path or not os.path.isfile(path):
            return self._json({"error": f"File not found: {path}"}, 404)
        try:
            t0 = time.perf_counter()
            lf = pl.scan_parquet(path)
            schema = lf.collect_schema()
            df = lf.head(n).collect()
            elapsed = time.perf_counter() - t0
            mem_bytes = df.estimated_size()
            self._json({
                "columns": df.columns,
                "dtypes": [str(d) for d in df.dtypes],
                "data": df.to_dicts(),
                "total_rows": len(df),
                "schema": {k: str(v) for k, v in schema.items()},
                "elapsed_ms": round(elapsed * 1000, 2),
                "memory_bytes": mem_bytes,
            })
        except Exception as e:
            self._json({"error": str(e)}, 400)

    def _handle_query(self):
        try:
            body = self._read_body()
            scan_path = body.get("scan_path")
            commands = body.get("commands", "")
            if not scan_path:
                return self._json({"error": "No scan_path. Click a parquet file first."}, 400)

            lower = commands.lower()
            has_filter = "filter" in lower or "where" in lower or "head" in lower or "limit" in lower or "slice" in lower or "tail" in lower
            has_collect = "collect" in lower
            warn = has_collect and not has_filter

            t0 = time.perf_counter()
            result = _execute_lazy(scan_path, commands)
            elapsed = time.perf_counter() - t0
            result["elapsed_ms"] = round(elapsed * 1000, 2)
            
            if result.get("type") == "table" and result.get("data"):
                df = pl.DataFrame(result["data"])
                result["memory_bytes"] = df.estimated_size()
            
            if warn:
                result["warning"] = "No filter/head/limit detected. collect loads all matching data into memory."
            self._json(result)
        except Exception as e:
            self._json({"error": str(e)}, 400)

    def log_message(self, fmt, *args):
        if "/api/" in str(args[0]):
            super().log_message(fmt, *args)


def _build_tree(path, depth=1):
    name = os.path.basename(path) or path
    if os.path.isfile(path):
        return {"name": name, "path": path, "type": "file", "size": os.path.getsize(path)}
    if not os.path.isdir(path):
        return {"name": name, "path": path, "type": "unknown"}
    node = {"name": name, "path": path, "type": "directory", "children": []}
    if depth <= 0:
        return node
    try:
        entries = sorted(os.listdir(path), key=lambda x: (not os.path.isdir(os.path.join(path, x)), x.lower()))
    except PermissionError:
        return node
    for entry in entries:
        if entry.startswith("."):
            continue
        full = os.path.join(path, entry)
        if os.path.isdir(full):
            node["children"].append(_build_tree(full, depth - 1))
        elif entry.endswith((".parquet", ".parq", ".pq")):
            node["children"].append({
                "name": entry, "path": full, "type": "file",
                "size": os.path.getsize(full),
            })
    return node


_SIMPLE_CMDS = {
    "head", "tail", "limit", "slice", "select", "filter", "where",
    "sort", "with_column", "with_columns", "collect", "fetch",
    "schema", "columns", "count", "describe", "unique", "drop", "rename",
}


def _is_simple_command(low):
    first_word = low.split()[0] if low.split() else ""
    cmd_name = first_word.split("(")[0]
    return cmd_name in _SIMPLE_CMDS


def _parse_blocks(commands):
    lines = commands.split("\n")
    blocks = []
    current = []
    is_chain = []
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            if current:
                blocks.append(_join_block(current, is_chain))
                current = []
                is_chain = []
            continue
        continuation = (
            stripped.startswith(".") or
            stripped.startswith(")") or
            (line and line[0] in " \t" and current)
        )
        if continuation and current:
            current.append(stripped)
            is_chain.append(True)
        else:
            if current:
                blocks.append(_join_block(current, is_chain))
            current = [stripped]
            is_chain = [False]
    if current:
        blocks.append(_join_block(current, is_chain))
    return blocks


def _join_block(lines, is_chain):
    parts = []
    for i, line in enumerate(lines):
        if i > 0 and is_chain[i]:
            parts.append(line)
        else:
            if parts:
                parts.append("\n")
            parts.append(line)
    return "".join(parts)


def _execute_lazy(scan_path, commands):
    lf = pl.scan_parquet(scan_path)
    blocks = _parse_blocks(commands)
    if not blocks:
        df = lf.head(20).collect()
        return {"type": "table", "columns": df.columns, "dtypes": [str(d) for d in df.dtypes],
                "data": df.to_dicts(), "total_rows": len(df)}

    ns = {"__builtins__": {}, "pl": pl, "col": pl.col, "lf": lf}

    for block in blocks:
        text = block.strip()
        low = text.lower()

        if low == "help":
            return {"type": "text", "text": _HELP_TEXT}

        if _is_simple_command(low):
            result = _run_simple_command(lf, text, ns)
            if isinstance(result, dict):
                return result
            lf = result
        else:
            if text.startswith("."):
                text = "lf" + text
            elif not text.startswith("lf.") and not text.startswith("pl."):
                text = "lf." + text
            try:
                result = eval(text, {"__builtins__": {}}, ns)
                if isinstance(result, pl.LazyFrame):
                    lf = result
                elif isinstance(result, pl.DataFrame):
                    return {"type": "table", "columns": result.columns,
                            "dtypes": [str(d) for d in result.dtypes],
                            "data": result.to_dicts(), "total_rows": len(result)}
            except Exception as e:
                raise ValueError(f"Expression error: {e}\n\nBlock:\n{text}")

    df = lf.head(100).collect()
    return {"type": "table", "columns": df.columns, "dtypes": [str(d) for d in df.dtypes],
            "data": df.to_dicts(), "total_rows": len(df), "truncated": True}


def _run_simple_command(lf, text, ns):
    low = text.lower()
    if low.startswith("head"):
        n = int(text.split()[1]) if len(text.split()) > 1 else 20
        return lf.head(n)
    elif low.startswith("limit") or low.startswith("slice"):
        parts = text.split()
        return lf.limit(int(parts[1]))
    elif low.startswith("tail"):
        n = int(text.split()[1]) if len(text.split()) > 1 else 20
        return lf.tail(n)
    elif low.startswith("select"):
        expr = text[len("select"):].strip()
        cols = [c.strip() for c in expr.split(",")]
        return lf.select([pl.col(c) for c in cols if c])
    elif low.startswith("filter") or low.startswith("where"):
        kw = "filter" if low.startswith("filter") else "where"
        expr = text[len(kw):].strip()
        return lf.filter(eval(expr, ns))
    elif low.startswith("sort"):
        parts = text[len("sort"):].strip().split(",")
        by = parts[0].strip()
        desc = "desc" in low
        return lf.sort(by, descending=desc)
    elif low.startswith("with_column") or low.startswith("with_columns"):
        kw = "with_columns" if low.startswith("with_columns") else "with_column"
        expr = text[len(kw):].strip()
        return lf.with_columns(eval(expr, ns))
    elif low == "collect" or low == "fetch all":
        df = lf.collect()
        return {"type": "table", "columns": df.columns, "dtypes": [str(d) for d in df.dtypes],
                "data": df.to_dicts(), "total_rows": len(df)}
    elif low == "schema":
        s = lf.collect_schema()
        lines_out = [f"  {k}: {v}" for k, v in s.items()]
        return {"type": "text", "text": "Schema:\n" + "\n".join(lines_out)}
    elif low == "columns":
        cols = lf.collect_schema().names()
        return {"type": "text", "text": "Columns:\n" + "\n".join(f"  {c}" for c in cols)}
    elif low == "count":
        c = lf.select(pl.len()).collect().item()
        return {"type": "text", "text": f"Row count: {c}"}
    elif low.startswith("describe"):
        df = lf.describe().collect()
        return {"type": "table", "columns": df.columns, "dtypes": [str(d) for d in df.dtypes],
                "data": df.to_dicts(), "total_rows": len(df)}
    elif low.startswith("unique"):
        parts = text[len("unique"):].strip()
        if parts:
            return lf.unique(subset=[c.strip() for c in parts.split(",")])
        return lf.unique()
    elif low.startswith("drop"):
        cols = [c.strip() for c in text[len("drop"):].strip().split(",")]
        return lf.drop([c for c in cols if c])
    elif low.startswith("rename"):
        expr = text[len("rename"):].strip()
        mapping = eval(expr, {"__builtins__": {}}, {})
        return lf.rename(mapping)
    elif low.startswith("group_by") or low.startswith("groupby"):
        kw = "group_by" if low.startswith("group_by") else "groupby"
        expr = text[len(kw):].strip()
        return lf.group_by(eval(expr, ns))
    else:
        raise ValueError(f"Unknown command: '{text}'. Type 'help' for usage.")


_HELP_TEXT = """\
Parquet Query DSL (polars-powered)
===================================

File: click a .parquet file in the tree to set it as scan target.

Two input styles supported:

Style 1 - Simple commands (one per line):
  head [N]                  First N rows (default 20)
  tail [N]                  Last N rows
  limit N / slice N         Limit to N rows
  select col1, col2         Select columns
  filter <expr>             Filter rows
  where <expr>              Alias for filter
  sort col [desc]           Sort by column
  with_columns <expr>       Add/modify columns
  unique [col1, col2]       Deduplicate
  drop col1, col2           Remove columns
  rename {"old": "new"}     Rename columns
  describe                  Summary statistics
  schema                    Show column types
  columns                   List column names
  count                     Row count
  collect                   Execute and return ALL rows (use with caution!)

Style 2 - Polars expressions (multi-line, method chains):
  group_by('col1', 'col2')
  .agg(
    pl.col('x').sum().alias('x_sum'),
    pl.col('y').mean().alias('y_mean')
  )
  .sort('x_sum', descending=True)
  .head(10)

  lf.filter(col('age') > 30).select(['name', 'age'])

  Any valid polars LazyFrame expression works.
  Variables available: lf (LazyFrame), pl (polars), col (pl.col)

Filter expressions use col('name') or pl.col('name'):
  filter col('age') > 30
  filter (col('city') == 'NYC') & (col('age') > 25)
  filter col('name').str.starts_with('A')
  filter col('value').is_between(10, 100)

Without filter/head/limit, collect triggers a memory warning.
Non-collect queries auto-limit to 100 rows."""


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    with http.server.HTTPServer(("", PORT), Handler) as httpd:
        print(f"Parquet Viewer running at http://localhost:{PORT}")
        print(f"Python: {PYTHON}")
        print(f"Polars: {pl.__version__}")
        print("Press Ctrl+C to stop.\n")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nStopped.")
