#!/usr/bin/env python3
"""Export MediaWiki page to clean Markdown with flattened tables.

- Fetches `?action=render` content.
- Converts headings/paragraphs/lists to Markdown.
- Converts HTML tables to pipe tables.
- Expands rowspan/colspan by duplicating cell values.
- Optionally removes section separator rows and deduplicates identical tables.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import ssl
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit
from urllib.request import Request, urlopen


class Node:
    def __init__(self, tag: str, attrs: dict[str, str] | None = None):
        self.tag = tag
        self.attrs = attrs or {}
        self.children: list[Node | str] = []

    def append(self, child: "Node | str") -> None:
        self.children.append(child)


class DomParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("root")
        self.stack: list[Node] = [self.root]
        self.skip_depth = 0

    def handle_starttag(self, tag, attrs):
        if self.skip_depth:
            self.skip_depth += 1
            return
        if tag in {"script", "style", "noscript"}:
            self.skip_depth = 1
            return
        node = Node(tag, dict(attrs))
        self.stack[-1].append(node)
        self.stack.append(node)

    def handle_endtag(self, tag):
        if self.skip_depth:
            self.skip_depth -= 1
            return
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                self.stack = self.stack[:i]
                return

    def handle_data(self, data):
        if self.skip_depth or not data:
            return
        self.stack[-1].append(data)


def fetch_render(url: str, insecure: bool) -> str:
    parts = urlsplit(url)
    query = parts.query
    if query:
        if "action=" not in query:
            query = f"{query}&action=render"
    else:
        query = "action=render"
    render_url = urlunsplit((parts.scheme, parts.netloc, parts.path, query, ""))

    req = Request(render_url, headers={"User-Agent": "wb-fw-skills/wiki_to_flat_md"})
    context = ssl._create_unverified_context() if insecure else None
    with urlopen(req, timeout=30, context=context) as resp:
        return resp.read().decode("utf-8", errors="replace")


def find_first(node: Node, tag: str, cls: str | None = None) -> Node | None:
    for ch in node.children:
        if isinstance(ch, str):
            continue
        if ch.tag == tag:
            if cls is None:
                return ch
            classes = ch.attrs.get("class", "").split()
            if cls in classes:
                return ch
        found = find_first(ch, tag, cls)
        if found is not None:
            return found
    return None


def collapse_ws(text: str) -> str:
    text = text.replace("\xa0", " ").replace("\r", " ")
    return " ".join(text.split())


def tidy_text(text: str) -> str:
    # Normalize spacing around punctuation and brackets after whitespace collapsing.
    text = re.sub(r"\s+([,.;:!?])", r"\1", text)
    text = re.sub(r"\(\s+", "(", text)
    text = re.sub(r"\s+\)", ")", text)
    text = re.sub(r"\[\s+", "[", text)
    text = re.sub(r"\s+\]", "]", text)
    return text.strip()


def text_of(node: Node | str) -> str:
    if isinstance(node, str):
        return tidy_text(collapse_ws(node))

    out: list[str] = []

    def rec(n: Node | str):
        if isinstance(n, str):
            t = collapse_ws(n)
            if t:
                out.append(t)
            return
        if n.tag == "br":
            out.append("\n")
            return
        for c in n.children:
            rec(c)

    rec(node)

    if "\n" not in out:
        return tidy_text(collapse_ws(" ".join(out)))

    chunks: list[str] = []
    cur: list[str] = []
    for p in out:
        if p == "\n":
            if cur:
                chunks.append(" ".join(cur))
                cur = []
        else:
            cur.append(p)
    if cur:
        chunks.append(" ".join(cur))

    return "<br>".join(tidy_text(collapse_ws(c)) for c in chunks if c.strip())


def direct_children(node: Node, tags: set[str]) -> list[Node]:
    return [ch for ch in node.children if isinstance(ch, Node) and ch.tag in tags]


def parse_int_attr(node: Node, key: str) -> int:
    val = node.attrs.get(key, "1").strip()
    try:
        v = int(val)
        return v if v > 0 else 1
    except ValueError:
        return 1


def is_section_row(tr: Node) -> bool:
    cells = direct_children(tr, {"th", "td"})
    if len(cells) != 1:
        return False
    cell = cells[0]
    if parse_int_attr(cell, "colspan") <= 1:
        return False
    # Generic heuristic: short one-cell rows spanning many columns are usually section labels.
    txt = text_of(cell).strip()
    return bool(txt) and len(txt) <= 80


def normalize_header(value: str, idx: int) -> str:
    v = value.strip()
    return v if v else f"column_{idx + 1}"


def make_default_headers(width: int) -> list[str]:
    if width == 2:
        return ["key", "value"]
    return [f"column_{i + 1}" for i in range(width)]


def is_default_header(name: str) -> bool:
    return bool(re.fullmatch(r"column_\d+", name.strip()))


def is_repeated_section_data_row(row: list[str]) -> bool:
    non_empty = [c.strip() for c in row if c.strip()]
    if len(non_empty) < 2:
        return False
    return len(set(non_empty)) == 1


def drop_empty_default_columns(headers: list[str], data_rows: list[list[str]]) -> tuple[list[str], list[list[str]]]:
    if not headers:
        return headers, data_rows

    keep_idx: list[int] = []
    for i, h in enumerate(headers):
        has_data = any(i < len(row) and row[i].strip() for row in data_rows)
        if is_default_header(h) and not has_data:
            continue
        keep_idx.append(i)

    if not keep_idx:
        return headers, data_rows

    new_headers = [headers[i] for i in keep_idx]
    new_rows = [[row[i] if i < len(row) else "" for i in keep_idx] for row in data_rows]
    return new_headers, new_rows


def esc_md(v: str) -> str:
    return v.replace("|", "\\|").replace("\n", " ").strip()


def table_signature(headers: list[str], data_rows: list[list[str]]) -> str:
    sig_src = "\n".join(["\t".join(headers)] + ["\t".join(r) for r in data_rows])
    return hashlib.sha256(sig_src.encode("utf-8")).hexdigest()


def render_table(table: Node, drop_section_rows: bool = True) -> tuple[str, str]:
    caption = ""
    for ch in table.children:
        if isinstance(ch, Node) and ch.tag == "caption":
            caption = text_of(ch)
            break

    row_nodes: list[Node] = []

    def collect_rows(n: Node):
        for ch in n.children:
            if isinstance(ch, str):
                continue
            if ch.tag == "tr":
                row_nodes.append(ch)
            else:
                collect_rows(ch)

    collect_rows(table)
    if not row_nodes:
        return "", ""

    grid: list[list[str | None]] = []
    row_has_td: list[bool] = []

    for r, tr in enumerate(row_nodes):
        if drop_section_rows and is_section_row(tr):
            row_has_td.append(True)
            while len(grid) <= r:
                grid.append([])
            continue

        cells = direct_children(tr, {"th", "td"})
        row_has_td.append(any(c.tag == "td" for c in cells))
        while len(grid) <= r:
            grid.append([])

        cidx = 0
        for cell in cells:
            while cidx < len(grid[r]) and grid[r][cidx] is not None:
                cidx += 1

            val = text_of(cell)
            rs = parse_int_attr(cell, "rowspan")
            cs = parse_int_attr(cell, "colspan")

            for rr in range(r, r + rs):
                while len(grid) <= rr:
                    grid.append([])
                row = grid[rr]
                while len(row) < cidx + cs:
                    row.append(None)
                for cc in range(cidx, cidx + cs):
                    row[cc] = val

            cidx += cs

    width = max((len(r) for r in grid), default=0)
    rows = [[(cell or "") for cell in row] + [""] * (width - len(row)) for row in grid]
    rows = [r for r in rows if any(c.strip() for c in r)]
    if not rows:
        return "", ""

    header_rows = 0
    for has_td in row_has_td:
        if has_td:
            break
        header_rows += 1

    if header_rows <= 0:
        headers = make_default_headers(len(rows[0]))
        data_rows = rows
    elif header_rows == 1:
        headers = [normalize_header(h, i) for i, h in enumerate(rows[0])]
        data_rows = rows[1:]
    else:
        headers = []
        for i in range(len(rows[0])):
            parts: list[str] = []
            for hr in range(header_rows):
                v = rows[hr][i].strip()
                if v and (not parts or v != parts[-1]):
                    parts.append(v)
            headers.append(normalize_header(" / ".join(parts), i))
        data_rows = rows[header_rows:]

    if drop_section_rows:
        data_rows = [row for row in data_rows if not is_repeated_section_data_row(row)]

    headers, data_rows = drop_empty_default_columns(headers, data_rows)

    lines: list[str] = []
    if caption:
        lines.append(f"### {caption}")
        lines.append("")

    lines.append("| " + " | ".join(esc_md(h) for h in headers) + " |")
    lines.append("| " + " | ".join("---" for _ in headers) + " |")
    for row in data_rows:
        lines.append("| " + " | ".join(esc_md(c) for c in row) + " |")
    lines.append("")

    return "\n".join(lines), table_signature(headers, data_rows)


def render_block(
    node: Node,
    out: list[str],
    seen_tables: set[str],
    level_shift: int = 0,
    drop_section_rows: bool = True,
) -> None:
    if node.tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
        lvl = int(node.tag[1]) + level_shift
        lvl = 1 if lvl < 1 else (6 if lvl > 6 else lvl)
        txt = text_of(node)
        if txt:
            out.append("#" * lvl + " " + txt)
            out.append("")
        return

    if node.tag == "p":
        txt = text_of(node)
        if txt:
            out.append(txt)
            out.append("")
        return

    if node.tag in {"ul", "ol"}:
        li_nodes = direct_children(node, {"li"})
        for idx, li in enumerate(li_nodes, start=1):
            txt = text_of(li)
            if not txt:
                continue
            prefix = f"{idx}." if node.tag == "ol" else "-"
            out.append(f"{prefix} {txt}")
        out.append("")
        return

    if node.tag == "table":
        table_md, sig = render_table(table=node, drop_section_rows=drop_section_rows)
        if not table_md:
            return
        if sig and sig in seen_tables:
            return
        if sig:
            seen_tables.add(sig)
        out.append(table_md)
        return

    for ch in node.children:
        if isinstance(ch, Node):
            render_block(
                ch,
                out,
                seen_tables,
                level_shift=level_shift,
                drop_section_rows=drop_section_rows,
            )


def main() -> int:
    ap = argparse.ArgumentParser(description="Export MediaWiki page as flattened Markdown.")
    ap.add_argument("--url", required=True, help="Source page URL")
    ap.add_argument("--out", required=True, help="Output .md path")
    ap.add_argument("--insecure", action="store_true", help="Disable TLS verification")
    ap.add_argument(
        "--keep-section-rows",
        action="store_true",
        help="Keep one-cell table section separator rows.",
    )
    args = ap.parse_args()

    try:
        html = fetch_render(args.url, args.insecure)
        parser = DomParser()
        parser.feed(html)

        root = find_first(parser.root, "div", "mw-parser-output")
        if root is None:
            root = find_first(parser.root, "body") or parser.root

        out: list[str] = [f"# {args.url}", ""]
        seen_tables: set[str] = set()
        for ch in root.children:
            if isinstance(ch, Node):
                render_block(
                    ch,
                    out,
                    seen_tables,
                    drop_section_rows=not args.keep_section_rows,
                )

        cleaned: list[str] = []
        blank = False
        for line in out:
            is_blank = line.strip() == ""
            if is_blank and blank:
                continue
            cleaned.append(line.rstrip())
            blank = is_blank

        Path(args.out).write_text("\n".join(cleaned).strip() + "\n", encoding="utf-8")
        print(args.out)
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
