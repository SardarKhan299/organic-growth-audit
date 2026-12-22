#!/usr/bin/env python3
"""Export any Markdown growth report to a clean, print-styled stakeholder PDF.

Uses pandoc (GFM -> HTML5) when available with a pure Python 3 stdlib fallback,
then renders to PDF via headless Chrome/Chromium/Brave/Edge (or weasyprint/wkhtmltopdf).
Zero raw Markdown syntax, clean table wrapping, executive typography.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PRINT_CSS = """
@page {
  size: A4;
  margin: 16mm 14mm 18mm 14mm;
  @bottom-right {
    content: "Page " counter(page) " of " counter(pages);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    font-size: 8.5pt;
    color: #64748b;
  }
}
* { box-sizing: border-box; }
body {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  font-size: 10pt;
  line-height: 1.55;
  color: #1e293b;
  margin: 0;
  padding: 0;
}
.report-banner {
  border-left: 4px solid #0f766e;
  background: #f0fdfa;
  padding: 10px 14px;
  margin-bottom: 18px;
  border-radius: 0 6px 6px 0;
  font-size: 8.5pt;
  color: #115e59;
}
h1 {
  font-size: 19pt;
  line-height: 1.25;
  color: #0f172a;
  margin: 0 0 12px 0;
  padding-bottom: 8px;
  border-bottom: 2px solid #0f766e;
  page-break-after: avoid;
}
h2 {
  font-size: 13.5pt;
  color: #0f172a;
  margin: 22px 0 8px 0;
  padding-bottom: 4px;
  border-bottom: 1px solid #cbd5e1;
  page-break-after: avoid;
}
h3 {
  font-size: 11pt;
  color: #0f766e;
  margin: 14px 0 6px 0;
  page-break-after: avoid;
}
p { margin: 0 0 8px 0; }
ul, ol { margin: 4px 0 10px 0; padding-left: 20px; }
li { margin-bottom: 4px; }
hr { border: none; border-top: 1px solid #e2e8f0; margin: 14px 0; }
code {
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  font-size: 8.5pt;
  background: #f1f5f9;
  color: #0f172a;
  padding: 1px 4px;
  border-radius: 3px;
  word-break: break-word;
}
pre {
  background: #0f172a;
  color: #f8fafc;
  padding: 10px 12px;
  border-radius: 6px;
  overflow-x: hidden;
  white-space: pre-wrap;
  word-break: break-word;
  font-size: 8.2pt;
  line-height: 1.45;
  page-break-inside: avoid;
}
pre code {
  background: transparent;
  color: inherit;
  padding: 0;
}
table {
  width: 100%;
  border-collapse: collapse;
  margin: 10px 0 14px 0;
  font-size: 8.4pt;
  line-height: 1.4;
  table-layout: auto;
}
thead { display: table-header-group; }
tr { page-break-inside: avoid; }
th {
  background: #0f172a;
  color: #ffffff;
  text-align: left;
  font-weight: 600;
  padding: 6px 7px;
  border: 1px solid #0f172a;
}
th code {
  background: rgba(255, 255, 255, 0.16);
  color: #ffffff;
}
td {
  padding: 6px 7px;
  border: 1px solid #cbd5e1;
  vertical-align: top;
  overflow-wrap: break-word;
  word-break: normal;
}
td:first-child {
  white-space: nowrap;
}
td code {
  overflow-wrap: anywhere;
}
tbody tr:nth-child(even) { background: #f8fafc; }
blockquote {
  margin: 10px 0;
  padding: 8px 12px;
  border-left: 3px solid #64748b;
  background: #f8fafc;
  color: #334155;
}
strong { color: #0f172a; }
a { color: #0f766e; text-decoration: none; word-break: break-all; }
"""


def inline_md_to_html(text: str) -> str:
    escaped = html.escape(text)
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escaped)
    escaped = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2">\1</a>', escaped)
    return escaped


def fallback_md_to_html(md_text: str) -> str:
    """Zero-dependency GFM-subset converter if pandoc is unavailable."""
    lines = md_text.splitlines()
    out: list[str] = []
    i = 0
    in_code = False
    code_buf: list[str] = []

    while i < len(lines):
        line = lines[i]
        if line.strip().startswith("```"):
            if in_code:
                out.append("<pre><code>" + html.escape("\n".join(code_buf)) + "</code></pre>")
                code_buf = []
                in_code = False
            else:
                in_code = True
            i += 1
            continue
        if in_code:
            code_buf.append(line)
            i += 1
            continue

        stripped = line.strip()
        if not stripped:
            i += 1
            continue
        if stripped == "---":
            out.append("<hr />")
            i += 1
            continue

        # Table block
        if "|" in stripped and i + 1 < len(lines) and re.match(r"^\|?[\s:\-|]+\|?$", lines[i + 1].strip()):
            headers = [c.strip() for c in stripped.strip("|").split("|")]
            out.append("<table><thead><tr>" + "".join(f"<th>{inline_md_to_html(h)}</th>" for h in headers) + "</tr></thead><tbody>")
            i += 2
            while i < len(lines) and "|" in lines[i] and lines[i].strip():
                cols = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                out.append("<tr>" + "".join(f"<td>{inline_md_to_html(c)}</td>" for c in cols) + "</tr>")
                i += 1
            out.append("</tbody></table>")
            continue

        m = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if m:
            lvl = len(m.group(1))
            out.append(f"<h{lvl}>{inline_md_to_html(m.group(2))}</h{lvl}>")
            i += 1
            continue

        if re.match(r"^[-*]\s+", stripped):
            out.append("<ul>")
            while i < len(lines) and re.match(r"^\s*[-*]\s+", lines[i]):
                item = re.sub(r"^\s*[-*]\s+", "", lines[i])
                out.append(f"<li>{inline_md_to_html(item)}</li>")
                i += 1
            out.append("</ul>")
            continue

        if re.match(r"^\d+\.\s+", stripped):
            out.append("<ol>")
            while i < len(lines) and re.match(r"^\s*\d+\.\s+", lines[i]):
                item = re.sub(r"^\s*\d+\.\s+", "", lines[i])
                out.append(f"<li>{inline_md_to_html(item)}</li>")
                i += 1
            out.append("</ol>")
            continue

        out.append(f"<p>{inline_md_to_html(stripped)}</p>")
        i += 1

    return "\n".join(out)


def markdown_to_html_body(md_path: Path) -> str:
    pandoc = shutil.which("pandoc")
    if pandoc:
        proc = subprocess.run(
            [pandoc, "--from=gfm", "--to=html5", str(md_path)],
            capture_output=True,
            text=True,
            timeout=60,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            return proc.stdout
    return fallback_md_to_html(md_path.read_text(encoding="utf-8"))


def find_browser_binary() -> str | None:
    candidates = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
    ]
    for cand in candidates:
        if cand and Path(cand).exists():
            return cand
    return None


def render_html_to_pdf(html_path: Path, pdf_path: Path) -> tuple[bool, str]:
    browser = find_browser_binary()
    if browser:
        with tempfile.TemporaryDirectory(prefix="oga_chrome_") as profile_dir:
            cmd = [
                browser,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--disable-extensions",
                f"--user-data-dir={profile_dir}",
                "--no-pdf-header-footer",
                f"--print-to-pdf={pdf_path.resolve()}",
                html_path.resolve().as_uri(),
            ]
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
            if pdf_path.exists() and pdf_path.stat().st_size > 1000:
                return True, f"Rendered via headless browser ({Path(browser).name})"
            # Fallback to legacy --headless flag if --headless=new failed
            cmd[1] = "--headless"
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
            if pdf_path.exists() and pdf_path.stat().st_size > 1000:
                return True, f"Rendered via headless browser ({Path(browser).name})"
            return False, proc.stderr.strip() or proc.stdout.strip()

    weasy = shutil.which("weasyprint")
    if weasy:
        proc = subprocess.run([weasy, str(html_path), str(pdf_path)], capture_output=True, text=True, timeout=90)
        if proc.returncode == 0 and pdf_path.exists():
            return True, "Rendered via weasyprint"

    wkhtml = shutil.which("wkhtmltopdf")
    if wkhtml:
        proc = subprocess.run([wkhtml, str(html_path), str(pdf_path)], capture_output=True, text=True, timeout=90)
        if proc.returncode == 0 and pdf_path.exists():
            return True, "Rendered via wkhtmltopdf"

    return False, "No supported PDF engine found (Chrome/Chromium/Brave/Edge, weasyprint, or wkhtmltopdf)."


def main() -> int:
    parser = argparse.ArgumentParser(description="Export Markdown growth audit report to styled PDF.")
    parser.add_argument("--input", required=True, help="Path to MASTER_GROWTH_PLAN.md")
    parser.add_argument("--out", required=True, help="Output PDF path (e.g. MASTER_GROWTH_PLAN.pdf)")
    parser.add_argument("--title", default="", help="Optional document title for PDF metadata")
    parser.add_argument("--verdict", default="", help="Optional Gatekeeper verdict badge (e.g. 'PASS — 9.4/10')")
    args = parser.parse_args()

    md_path = Path(args.input).resolve()
    pdf_path = Path(args.out).resolve()
    pdf_path.parent.mkdir(parents=True, exist_ok=True)

    body_html = markdown_to_html_body(md_path)
    doc_title = args.title or md_path.stem.replace("_", " ")
    today = dt.date.today().isoformat()
    verdict_part = f" &nbsp;|&nbsp; <strong>Gatekeeper QA:</strong> {html.escape(args.verdict)}" if args.verdict else ""

    full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>{html.escape(doc_title)}</title>
  <style>{PRINT_CSS}</style>
</head>
<body>
  <div class="report-banner">
    <strong>Organic Growth Audit &amp; Execution Report</strong> &nbsp;|&nbsp; Generated: {today}{verdict_part}
  </div>
  {body_html}
</body>
</html>
"""

    with tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False, encoding="utf-8") as tmp:
        tmp.write(full_html)
        tmp_html = Path(tmp.name)

    try:
        ok, info = render_html_to_pdf(tmp_html, pdf_path)
    finally:
        tmp_html.unlink(missing_ok=True)

    if not ok:
        print(f"[export_pdf] FAILED: {info}", file=sys.stderr)
        return 1

    header = pdf_path.read_bytes()[:5]
    if header != b"%PDF-":
        print(f"[export_pdf] FAILED: Output does not have valid %PDF- header ({pdf_path})", file=sys.stderr)
        return 1

    size_kb = pdf_path.stat().st_size / 1024.0
    print(f"[export_pdf] OK: {pdf_path} ({size_kb:.1f} KB) — {info}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
