#!/usr/bin/env python3
"""Export any Markdown growth report to a clean, print-styled stakeholder PDF (v2.0.0).

Upgrades:
- Mermaid blocks: rendered to inline SVG via `mmdc` when installed (unique IDs, HTML labels enabled);
  otherwise replaced with a clean boxed note: "Diagram: see the Markdown source". Never prints raw diagram code.
- GitHub callouts (> [!NOTE], [!TIP], [!IMPORTANT], [!WARNING], [!CAUTION]) -> styled HTML callout boxes.
- Long code blocks break cleanly across pages; headings stay glued to following block; page numbers only.
- Post-render text inspection via `pdftotext` (or pure-Python PDF stream fallback) exits non-zero if
  raw code fences (```), callout tags ([!NOTE]), "flowchart ", "gantt", or Markdown table dividers leak.
- Prints PDF page count and uses the honest Gatekeeper banner: PASSED/FAILED + BLOCK/WARN counts (model-reviewed).

Pure Python 3.10+ stdlib only (optional CLI tools detected at runtime).
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
import zlib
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
.report-banner.failed {
  border-left-color: #b91c1c;
  background: #fef2f2;
  color: #991b1b;
}
h1, h2, h3, h4 {
  page-break-after: avoid;
  break-after: avoid;
}
h1 {
  font-size: 18.5pt;
  line-height: 1.25;
  color: #0f172a;
  margin: 0 0 12px 0;
  padding-bottom: 8px;
  border-bottom: 2px solid #0f766e;
}
h2 {
  font-size: 13pt;
  color: #0f172a;
  margin: 20px 0 8px 0;
  padding-bottom: 4px;
  border-bottom: 1px solid #cbd5e1;
}
h3 {
  font-size: 10.8pt;
  color: #0f766e;
  margin: 13px 0 6px 0;
}
p { margin: 0 0 8px 0; orphans: 3; widows: 3; }
ul, ol { margin: 4px 0 10px 0; padding-left: 20px; }
li { margin-bottom: 4px; }
hr { border: none; border-top: 1px solid #e2e8f0; margin: 14px 0; }
code {
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  font-size: 8.4pt;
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
  font-size: 8.1pt;
  line-height: 1.45;
  page-break-inside: auto;
  break-inside: auto;
}
pre code {
  background: transparent;
  color: inherit;
  padding: 0;
}
.diagram-box {
  border: 1px dashed #64748b;
  background: #f8fafc;
  padding: 10px 14px;
  margin: 12px 0;
  border-radius: 6px;
  color: #334155;
  font-size: 9pt;
  page-break-inside: avoid;
}
.diagram-svg {
  margin: 12px 0;
  text-align: center;
  page-break-inside: avoid;
}
.diagram-svg svg {
  max-width: 100%;
  height: auto;
}
.callout {
  margin: 10px 0;
  padding: 9px 13px;
  border-left: 4px solid #0284c7;
  background: #f0f9ff;
  border-radius: 0 6px 6px 0;
  color: #0f172a;
  page-break-inside: avoid;
}
.callout-title {
  font-weight: 700;
  font-size: 8.8pt;
  text-transform: uppercase;
  letter-spacing: 0.03em;
  margin-bottom: 4px;
}
.callout-tip { border-left-color: #0f766e; background: #f0fdfa; }
.callout-important { border-left-color: #7c3aed; background: #f5f3ff; }
.callout-warning { border-left-color: #d97706; background: #fffbeb; }
.callout-caution { border-left-color: #dc2626; background: #fef2f2; }
table {
  width: 100%;
  border-collapse: collapse;
  margin: 10px 0 14px 0;
  font-size: 8.3pt;
  line-height: 1.38;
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
td code { overflow-wrap: break-word; word-break: normal; }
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

CALLOUT_LABELS = {
    "NOTE": ("Note", "callout-note"),
    "TIP": ("Tip", "callout-tip"),
    "IMPORTANT": ("Important", "callout-important"),
    "WARNING": ("Warning", "callout-warning"),
    "CAUTION": ("Caution", "callout-caution"),
}


def inline_md_to_html(text: str) -> str:
    escaped = html.escape(text)
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escaped)
    escaped = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2">\1</a>', escaped)
    return escaped


def render_mermaid_block(code: str, index: int) -> str:
    """Render a Mermaid block to inline SVG via mmdc if available; else return clean boxed note."""
    mmdc = shutil.which("mmdc")
    if mmdc:
        with tempfile.TemporaryDirectory(prefix="oga_mmdc_") as td:
            in_mmd = Path(td) / f"diag_{index}.mmd"
            out_svg = Path(td) / f"diag_{index}.svg"
            cfg = Path(td) / "mermaid.json"
            in_mmd.write_text(code, encoding="utf-8")
            cfg.write_text(json.dumps({"flowchart": {"htmlLabels": True}}), encoding="utf-8")
            proc = subprocess.run(
                [mmdc, "-i", str(in_mmd), "-o", str(out_svg), "-c", str(cfg), "-I", f"oga-mermaid-{index}"],
                capture_output=True,
                text=True,
                timeout=45,
            )
            if proc.returncode == 0 and out_svg.exists():
                svg_text = out_svg.read_text(encoding="utf-8")
                return f'<div class="diagram-svg">{svg_text}</div>'
    return '<div class="diagram-box"><strong>Diagram:</strong> see the Markdown source</div>'


def preprocess_markdown(md_text: str) -> tuple[str, dict[str, str]]:
    """Replace Mermaid fences & GitHub callouts with safe HTML placeholders before pandoc/fallback."""
    placeholders: dict[str, str] = {}
    counter = 0

    def next_token(html_snippet: str) -> str:
        nonlocal counter
        counter += 1
        tok = f"OGAHTMLTOKEN{counter}END"
        placeholders[tok] = html_snippet
        return f"\n\n{tok}\n\n"

    # 1. Replace ```mermaid ... ``` blocks
    mermaid_idx = 0

    def repl_mermaid(match: re.Match[str]) -> str:
        nonlocal mermaid_idx
        mermaid_idx += 1
        return next_token(render_mermaid_block(match.group(1), mermaid_idx))

    text = re.sub(r"```mermaid\s*\n(.*?)```", repl_mermaid, md_text, flags=re.DOTALL | re.IGNORECASE)

    # 2. Convert GitHub callouts (> [!NOTE] / [!TIP] / [!IMPORTANT] / [!WARNING] / [!CAUTION])
    lines = text.splitlines()
    out_lines: list[str] = []
    i = 0
    while i < len(lines):
        m = re.match(r"^\s*>\s*\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*(.*)$", lines[i], flags=re.IGNORECASE)
        if m:
            kind = m.group(1).upper()
            first_rest = m.group(2).strip()
            body_parts: list[str] = [first_rest] if first_rest else []
            i += 1
            while i < len(lines) and lines[i].lstrip().startswith(">"):
                body_parts.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            label, css_cls = CALLOUT_LABELS[kind]
            inner_html = "<br />".join(inline_md_to_html(p) for p in body_parts if p.strip())
            box = f'<div class="callout {css_cls}"><div class="callout-title">{label}</div><div>{inner_html}</div></div>'
            out_lines.append(next_token(box))
            continue
        out_lines.append(lines[i])
        i += 1

    return "\n".join(out_lines), placeholders


def restore_placeholders(html_body: str, placeholders: dict[str, str]) -> str:
    result = html_body
    for tok, snippet in placeholders.items():
        result = result.replace(f"<p>{tok}</p>", snippet).replace(tok, snippet)
    return result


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

        if stripped.startswith(">"):
            quote_lines: list[str] = []
            while i < len(lines) and lines[i].lstrip().startswith(">"):
                quote_lines.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            out.append("<blockquote>" + "<br />".join(inline_md_to_html(q) for q in quote_lines) + "</blockquote>")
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


def markdown_to_html_body(md_text: str) -> str:
    processed_md, placeholders = preprocess_markdown(md_text)
    pandoc = shutil.which("pandoc")
    if pandoc:
        with tempfile.NamedTemporaryFile(mode="w", suffix=".md", delete=False, encoding="utf-8") as tmp:
            tmp.write(processed_md)
            tmp_md = Path(tmp.name)
        try:
            proc = subprocess.run(
                [pandoc, "--from=gfm", "--to=html5", str(tmp_md)],
                capture_output=True,
                text=True,
                timeout=60,
            )
            if proc.returncode == 0 and proc.stdout.strip():
                return restore_placeholders(proc.stdout, placeholders)
        finally:
            tmp_md.unlink(missing_ok=True)
    return restore_placeholders(fallback_md_to_html(processed_md), placeholders)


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


def count_pdf_pages(pdf_path: Path) -> int:
    data = pdf_path.read_bytes()
    # Count /Type /Page (excluding /Type /Pages)
    return len(re.findall(rb"/Type\s*/Page\b(?!s)", data))


def extract_pdf_text(pdf_path: Path) -> tuple[str, str]:
    """Extract readable text from PDF using pdftotext if available, else pure-stdlib stream inspection."""
    pdftotext = shutil.which("pdftotext")
    if pdftotext:
        proc = subprocess.run([pdftotext, str(pdf_path), "-"], capture_output=True, text=True, timeout=30)
        if proc.returncode == 0:
            return proc.stdout, "pdftotext"

    # Pure-stdlib fallback: decompress FlateDecode streams and extract literal strings / hex text
    raw = pdf_path.read_bytes()
    chunks: list[str] = []
    for m in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", raw, flags=re.DOTALL):
        stream_bytes = m.group(1)
        try:
            decoded = zlib.decompress(stream_bytes).decode("latin-1", errors="ignore")
        except zlib.error:
            decoded = stream_bytes.decode("latin-1", errors="ignore")
        for lit in re.findall(r"\(([^()\\]*(?:\\.[^()\\]*)*)\)", decoded):
            chunks.append(lit.replace(r"\(", "(").replace(r"\)", ")").replace(r"\\", "\\"))
    return "\n".join(chunks), "stdlib-fallback"


def check_pdf_text_artifacts(extracted_text: str) -> list[str]:
    """Detect raw Markdown / Mermaid / callout syntax leaked into rendered PDF text."""
    leaks: list[str] = []
    checks = [
        (r"```", "Raw Markdown code fence (```)"),
        (r"\[!(?:NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]", "Raw GitHub callout tag ([!NOTE]/etc.)"),
        (r"\bflowchart\s+", "Raw Mermaid flowchart syntax ('flowchart ')"),
        (r"(?m)^\s*gantt\b", "Raw Mermaid gantt syntax ('gantt')"),
        (r"\|\s*:?-{3,}:?\s*\|", "Raw Markdown table divider (|---|)"),
    ]
    for pat, label in checks:
        if re.search(pat, extracted_text):
            leaks.append(label)
    return leaks


def format_banner(gatekeeper_status: str, blocks: int | None, warns: int | None, legacy_verdict: str) -> tuple[str, bool]:
    if gatekeeper_status:
        st = gatekeeper_status.strip().upper()
        counts = ""
        if blocks is not None or warns is not None:
            counts = f" — {blocks or 0} BLOCK, {warns or 0} WARN"
        return f"Independent Gatekeeper (model-reviewed): {st}{counts}", st == "FAILED"
    if legacy_verdict:
        v = legacy_verdict.strip()
        if "model-reviewed" not in v.lower():
            v = f"{v} (model-reviewed)"
        return f"Independent Gatekeeper: {v}", "fail" in v.lower()
    return "", False


def main() -> int:
    parser = argparse.ArgumentParser(description="Export Markdown growth audit report to styled PDF.")
    parser.add_argument("--input", required=True, help="Path to MASTER_GROWTH_PLAN.md")
    parser.add_argument("--out", required=True, help="Output PDF path")
    parser.add_argument("--title", default="", help="Optional document title for PDF metadata")
    parser.add_argument("--banner-title", default="Organic Growth Audit & Execution Report", help="Top banner label on page 1")
    parser.add_argument("--gatekeeper-status", default="", choices=["", "PASSED", "FAILED", "NEEDS_VALIDATION"], help="Gatekeeper verdict status")
    parser.add_argument("--blocks", type=int, default=None, help="Gatekeeper BLOCK count")
    parser.add_argument("--warns", type=int, default=None, help="Gatekeeper WARN count")
    parser.add_argument("--verdict", default="", help="Optional legacy verdict label (automatically labelled model-reviewed)")
    args = parser.parse_args()

    md_path = Path(args.input).resolve()
    pdf_path = Path(args.out).resolve()
    pdf_path.parent.mkdir(parents=True, exist_ok=True)

    md_text = md_path.read_text(encoding="utf-8")
    body_html = markdown_to_html_body(md_text)
    doc_title = args.title or md_path.stem.replace("_", " ")
    today = dt.date.today().isoformat()
    banner_text, is_failed = format_banner(args.gatekeeper_status, args.blocks, args.warns, args.verdict)
    verdict_part = f" &nbsp;|&nbsp; <strong>{html.escape(banner_text)}</strong>" if banner_text else ""
    banner_cls = "report-banner failed" if is_failed else "report-banner"
    banner_label = html.escape(args.banner_title.strip() or "Organic Growth Audit & Execution Report")

    full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>{html.escape(doc_title)}</title>
  <style>{PRINT_CSS}</style>
</head>
<body>
  <div class="{banner_cls}">
    <strong>{banner_label}</strong> &nbsp;|&nbsp; Generated: {today}{verdict_part}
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

    if pdf_path.read_bytes()[:5] != b"%PDF-":
        print(f"[export_pdf] FAILED: Output does not have valid %PDF- header ({pdf_path})", file=sys.stderr)
        return 1

    pages = count_pdf_pages(pdf_path)
    extracted, extractor = extract_pdf_text(pdf_path)
    leaks = check_pdf_text_artifacts(extracted)
    if leaks:
        print(f"[export_pdf] FAILED: Rendered PDF text contains raw syntax artifacts ({extractor}): {', '.join(leaks)}", file=sys.stderr)
        return 2

    size_kb = pdf_path.stat().st_size / 1024.0
    print(f"[export_pdf] OK: {pdf_path} ({size_kb:.1f} KB, {pages} page(s), verified via {extractor}) — {info}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
