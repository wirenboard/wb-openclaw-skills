#!/usr/bin/env python3
"""
Render a .json.jinja template into JSON.

This is a lightweight helper for template-testing workflows:
- Render Jinja2 template (supports {% include %} via search paths)
- Optionally validate that rendered output is valid JSON
- Optionally pretty-print JSON to make diffs readable

Examples:
  python3 scripts/render_jinja.py templates/foo.json.jinja -o /tmp/foo.json
  python3 scripts/render_jinja.py foo.json.jinja --vars '{"slave_id": 5}' > foo.json
  python3 scripts/render_jinja.py foo.json.jinja --vars-file vars.json --no-pretty
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    from jinja2 import Environment, FileSystemLoader, StrictUndefined, Undefined
except ImportError:  # pragma: no cover - runtime dependency check
    print("jinja2 is required. Install with: pip3 install jinja2", file=sys.stderr)
    raise SystemExit(1)


def die(msg: str, code: int = 2) -> None:
    print(msg, file=sys.stderr)
    raise SystemExit(code)


def load_vars(args) -> dict:
    vars_obj = {}
    if args.vars_file:
        p = Path(args.vars_file)
        try:
            vars_obj = json.loads(p.read_text(encoding="utf-8"))
        except FileNotFoundError:
            die(f"Vars file not found: {p}")
        except json.JSONDecodeError as e:
            die(f"Invalid JSON vars file: {p}: {e}")
    if args.vars:
        try:
            extra = json.loads(args.vars)
        except json.JSONDecodeError as e:
            die(f"Invalid --vars JSON: {e}")
        if not isinstance(extra, dict):
            die("--vars must be a JSON object")
        if isinstance(vars_obj, dict):
            vars_obj.update(extra)
        else:
            vars_obj = extra
    if vars_obj and not isinstance(vars_obj, dict):
        die("Vars must be a JSON object")
    return vars_obj


def main() -> None:
    p = argparse.ArgumentParser(description="Render .json.jinja to JSON.")
    p.add_argument("template", help="Path to template (.json.jinja)")
    p.add_argument("-o", "--out", help="Output file path (default: stdout)")
    p.add_argument(
        "--search-path",
        action="append",
        default=[],
        help="Extra directory for Jinja2 loader (repeatable). Default includes template directory.",
    )
    p.add_argument("--vars-file", help="JSON file with variables for template rendering")
    p.add_argument("--vars", help="Inline JSON object with variables for template rendering")
    p.add_argument(
        "--strict",
        action="store_true",
        help="Fail on undefined variables (recommended for tests)",
    )
    p.add_argument(
        "--no-validate-json",
        action="store_true",
        help="Do not validate that rendered output is valid JSON",
    )
    p.add_argument(
        "--no-pretty",
        action="store_true",
        help="Do not pretty-print JSON (keep renderer output as-is if validation is disabled)",
    )
    args = p.parse_args()

    tpl_path = Path(args.template)
    if not tpl_path.exists():
        die(f"Template not found: {tpl_path}")
    if tpl_path.is_dir():
        die(f"Template path is a directory: {tpl_path}")

    # Jinja loader needs a search root; include directory of the template by default.
    search_paths = [str(tpl_path.parent)]
    for sp in args.search_path:
        search_paths.append(str(Path(sp)))

    undefined = StrictUndefined if args.strict else Undefined
    env = Environment(
        loader=FileSystemLoader(search_paths),
        autoescape=False,
        undefined=undefined,
        keep_trailing_newline=True,
    )

    # Render using the template name relative to loader root. For the default loader root,
    # that's just the filename; includes will resolve within search_paths.
    template = env.get_template(tpl_path.name)
    vars_obj = load_vars(args)
    rendered = template.render(**vars_obj)

    validate_json = not args.no_validate_json
    pretty = not args.no_pretty

    out_text = rendered
    if validate_json:
        try:
            parsed = json.loads(rendered)
        except json.JSONDecodeError as e:
            die(f"Rendered output is not valid JSON: {e}")
        if pretty:
            out_text = json.dumps(parsed, ensure_ascii=False, indent=2) + "\n"
        else:
            out_text = json.dumps(parsed, ensure_ascii=False) + "\n"
    else:
        if not rendered.endswith("\n"):
            out_text = rendered + "\n"

    if args.out:
        Path(args.out).write_text(out_text, encoding="utf-8")
    else:
        sys.stdout.write(out_text)


if __name__ == "__main__":
    main()

