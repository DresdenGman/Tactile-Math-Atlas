#!/usr/bin/env python3
"""Write PDFs of the testing packet.

Uses fpdf2 (tested with 2.9.0) and DejaVu Sans, which contains the braille
glyphs. No network call and no TeX installation.

    python -m pip install fpdf2
    python docs/testing/render_pdf.py

The print checklist PDF must be one Letter page. The script exits non-zero
if that file comes out longer, so a later edit cannot quietly spill.
"""

from __future__ import annotations

import html
import re
import sys
from pathlib import Path

from fpdf import FPDF
from fpdf.fonts import TextStyle

HERE = Path(__file__).resolve().parent
OUT = HERE / "pdf"

FONT_CANDIDATES = (
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
)
MONO_CANDIDATES = (
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"),
)

DOCS = (
    ("PRINT_AND_SELF_TEST.md", 8.0, True),
    ("PRINT_SELF_TEST_RESULTS.md", 9.0, False),
    ("SCREEN_READER_SCRIPT.md", 9.0, False),
    ("TVI_TRANSCRIBER_REVIEW.md", 8.5, False),
)


def find_font(paths: tuple[Path, ...]) -> Path:
    for path in paths:
        if path.is_file():
            return path
    # Matplotlib ships the same DejaVu faces, braille block included.
    try:
        import matplotlib

        bundled = Path(matplotlib.__file__).parent / "mpl-data" / "fonts" / "ttf"
        for path in paths:
            if (bundled / path.name).is_file():
                return bundled / path.name
    except ImportError:
        pass
    raise SystemExit(
        "DejaVu Sans was not found. On Debian or Ubuntu: sudo apt-get install fonts-dejavu-core"
    )


def inline(text: str, *, rich: bool = True) -> str:
    if not rich:
        plain = re.sub(r"`([^`]+)`", r"\1", text)
        plain = re.sub(r"\*\*([^*]+)\*\*", r"\1", plain)
        plain = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1 (\2)", plain)
        return html.escape(plain, quote=False)
    escaped = html.escape(text, quote=False)
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda match: f'<a href="{html.escape(match.group(2), quote=True)}">{match.group(1)}</a>',
        escaped,
    )
    return escaped


def md_to_html(markdown: str) -> str:
    lines = markdown.splitlines()
    chunks: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("<!--") and line.endswith("-->"):
            i += 1
            continue
        if not line.strip():
            i += 1
            continue
        if line.startswith("```"):
            buff = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                buff.append(html.escape(lines[i]))
                i += 1
            i += 1
            chunks.append("<pre>" + "\n".join(buff) + "</pre>")
            continue
        if re.match(r"^#{1,6} ", line):
            level = len(line) - len(line.lstrip("#"))
            chunks.append(f"<h{level}>{inline(line[level + 1 :])}</h{level}>")
            i += 1
            continue
        if re.match(r"^(-{3,}|\*{3,})$", line.strip()):
            chunks.append("<hr>")
            i += 1
            continue
        if line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                raw = lines[i].strip().strip("|")
                cells = [cell.strip() for cell in raw.split("|")]
                if not re.match(r"^:?-+:?$", cells[0].replace(" ", "")):
                    rows.append(cells)
                i += 1
            body = []
            for index, cells in enumerate(rows):
                tag = "th" if index == 0 else "td"
                inner = "".join(f"<{tag}>{inline(cell, rich=False)}</{tag}>" for cell in cells)
                body.append(f"<tr>{inner}</tr>")
            chunks.append("<table>" + "".join(body) + "</table>")
            continue
        if re.match(r"^[-*] ", line):
            items = []
            while i < len(lines) and re.match(r"^[-*] ", lines[i]):
                items.append(f"<li>{inline(lines[i][2:])}</li>")
                i += 1
            chunks.append("<ul>" + "".join(items) + "</ul>")
            continue
        if re.match(r"^\d+\. ", line):
            items = []
            while i < len(lines) and re.match(r"^\d+\. ", lines[i]):
                items.append(f"<li>{inline(re.sub(r'^\d+\. ', '', lines[i]))}</li>")
                i += 1
            chunks.append("<ol>" + "".join(items) + "</ol>")
            continue
        para = [line]
        i += 1
        while i < len(lines) and lines[i].strip() and not _block_start(lines[i]):
            para.append(lines[i])
            i += 1
        chunks.append("<p>" + inline(" ".join(para)) + "</p>")
    return "\n".join(chunks)


def _block_start(line: str) -> bool:
    return bool(
        line.startswith("#")
        or line.startswith("|")
        or line.startswith("```")
        or line.startswith("<!--")
        or re.match(r"^[-*] ", line)
        or re.match(r"^\d+\. ", line)
        or re.match(r"^(-{3,}|\*{3,})$", line.strip())
    )


class Packet(FPDF):
    def __init__(self, doc_title: str, size: float, bottom: float):
        super().__init__(format="Letter", unit="mm")
        self.doc_title = doc_title
        self.size = size
        self.bottom = bottom
        regular = find_font((FONT_CANDIDATES[0],))
        bold = find_font((FONT_CANDIDATES[1],))
        mono = find_font(MONO_CANDIDATES)
        self.add_font("DejaVu", "", str(regular))
        self.add_font("DejaVu", "B", str(bold))
        self.add_font("DejaVuMono", "", str(mono))
        self.set_font("DejaVu", size=size)
        self.set_auto_page_break(auto=True, margin=self.bottom)
        self.set_title(doc_title)
        self.alias_nb_pages()

    def footer(self):
        self.set_y(-self.bottom + 2)
        self.set_font("DejaVu", size=7)
        self.set_text_color(60, 60, 60)
        self.cell(0, 6, f"{self.doc_title}    {self.page_no()}/{{nb}}", align="C")
        self.set_text_color(0, 0, 0)
        self.set_font("DejaVu", size=self.size)


def render_one(name: str, size: float, one_page: bool) -> tuple[Path, int]:
    source = HERE / name
    html_doc = md_to_html(source.read_text(encoding="utf-8"))
    margin = 9 if one_page else 12
    bottom = 8 if one_page else 12
    pdf = Packet(name, size, bottom)
    pdf.set_margins(margin, margin, margin)
    pdf.add_page()
    pdf.write_html(
        html_doc,
        font_family="DejaVu",
        tag_styles={
            "h1": TextStyle(font_family="DejaVu", font_style="B", font_size_pt=size + 3),
            "h2": TextStyle(font_family="DejaVu", font_style="B", font_size_pt=size + 1.5),
            "h3": TextStyle(font_family="DejaVu", font_style="B", font_size_pt=size + 0.5),
            "p": TextStyle(font_family="DejaVu", font_size_pt=size),
            "li": TextStyle(font_family="DejaVu", font_size_pt=size),
            "code": TextStyle(font_family="DejaVuMono", font_size_pt=max(size - 1, 7)),
            "pre": TextStyle(font_family="DejaVuMono", font_size_pt=max(size - 1, 7)),
        },
    )
    OUT.mkdir(parents=True, exist_ok=True)
    dest = OUT / (source.stem + ".pdf")
    pdf.output(dest)
    return dest, pdf.pages_count


def main() -> int:
    try:
        import fpdf  # noqa: F401
    except ImportError:
        print("fpdf2 is required: python -m pip install fpdf2", file=sys.stderr)
        return 1
    problems = []
    for name, size, one_page in DOCS:
        dest, pages = render_one(name, size, one_page)
        print(f"{dest.name}: {pages} page(s)")
        if one_page and pages != 1:
            problems.append(f"{dest.name} is {pages} pages; the checklist must be 1")
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
