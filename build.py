#!/usr/bin/env python3
"""Render RUNBOOK.md into index.html (styled, self-contained, theme-aware).

RUNBOOK.md is the single source. This handles exactly the Markdown subset the
runbook uses: headings, paragraphs, tables, fenced code, bullet lists, one
blockquote, and step lines of the form `**N. Title** _(tag)_`. No dependencies.
The stylesheet lives in style.css so the page design can change without
touching the converter.

Usage: python3 build.py
"""
import html
import re
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "RUNBOOK.md"
CSS = ROOT / "style.css"
OUT = ROOT / "index.html"

CHIP = {
    "new project": "info",
    "needs a step": "warn",
    "author skill first": "warn",
    "lifecycle": "neutral",
    "once the stack is scaffolded": "warn",
    "new project, capability gate": "info",
}


def inline(text):
    """Escape, then apply inline code, bold, italic, and links."""
    parts = re.split(r"(`[^`]+`)", text)
    out = []
    for part in parts:
        if part.startswith("`") and part.endswith("`") and len(part) > 1:
            out.append(f'<code class="inline">{html.escape(part[1:-1])}</code>')
            continue
        s = html.escape(part, quote=False)
        s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
        s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
        s = re.sub(r"(?<![\w*])_([^_]+)_(?![\w*])", r"<em>\1</em>", s)
        out.append(s)
    return "".join(out)


def slug(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def render_table(rows):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    head, body = cells[0], cells[2:]
    h = "".join(f"<th>{inline(c)}</th>" for c in head)
    b = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body)
    return f'<div class="tablewrap"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


def render_code(lines):
    out = []
    for line in lines:
        esc = html.escape(line)
        if line.lstrip().startswith("#"):
            esc = f'<span class="cmt">{esc}</span>'
        elif line.startswith("/gsd-") or line.startswith("/"):
            esc = f'<span class="prompt">›</span> {esc}'
        else:
            esc = re.sub(r"(\s)(#.*)$", r'\1<span class="cmt">\2</span>', esc)
        out.append(esc)
    return "<pre><code>" + "\n".join(out) + "</code></pre>"


def main():
    lines = SRC.read_text().splitlines()
    title = lede = meta = note = ""
    sections = []  # (id, num, title, [html blocks])
    cur = None
    in_steps = False
    i = 0

    def emit(block):
        nonlocal in_steps
        cur[3].append(block)

    while i < len(lines):
        line = lines[i]
        if line.startswith("# "):
            title = line[2:].strip()
        elif line.startswith("## "):
            if cur and in_steps:
                cur[3].append("</li></ol>")
                in_steps = False
            m = re.match(r"## (\d+)\. (.+)", line)
            num, t = (m.group(1), m.group(2)) if m else ("", line[3:])
            cur = (slug(t), num, t, [])
            sections.append(cur)
        elif cur is None:
            if line.startswith("**Validated"):
                meta = line
            elif line.startswith("> "):
                note = line[2:]
            elif line.strip() and not lede:
                lede = line.strip()
        elif line.startswith("### "):
            if in_steps:
                emit("</li></ol>")
                in_steps = False
            emit(f"<h3>{inline(line[4:])}</h3>")
        elif re.match(r"\*\*\d+\. .+\*\*", line):
            m = re.match(r"\*\*\d+\. (.+?)\*\*\s*(?:_\((.+)\)_)?", line)
            chip = ""
            if m.group(2):
                kind = CHIP.get(m.group(2).lower(), "neutral")
                chip = f'<div class="chiprow"><span class="chip {kind}">{html.escape(m.group(2))}</span></div>'
            emit(("</li><li>" if in_steps else '<ol class="steps"><li>') + f"<h3>{inline(m.group(1))}</h3>{chip}")
            in_steps = True
        elif line.startswith("```"):
            buf = []
            i += 1
            while not lines[i].startswith("```"):
                buf.append(lines[i])
                i += 1
            emit(render_code(buf))
        elif line.startswith("|"):
            buf = []
            while i < len(lines) and lines[i].startswith("|"):
                buf.append(lines[i])
                i += 1
            emit(render_table(buf))
            continue
        elif line.startswith("- "):
            buf = []
            while i < len(lines) and lines[i].startswith("- "):
                buf.append(f"<li>{inline(lines[i][2:])}</li>")
                i += 1
            emit('<ul class="tight">' + "".join(buf) + "</ul>")
            continue
        elif line.strip():
            emit(f"<p>{inline(line)}</p>")
        i += 1
    if in_steps:
        cur[3].append("</li></ol>")

    meta_html = "".join(
        f"<span>{inline(p.strip())}</span>" for p in meta.split("·")
    )
    toc = "".join(
        f'<a href="#{sid}">{num} · {html.escape(t)}</a>' for sid, num, t, _ in sections if num
    )
    body = "".join(
        f'<section id="{sid}"><h2>'
        + (f'<span class="num">{int(num):02d}</span> ' if num else "")
        + f'{html.escape(t)}</h2>{"".join(blocks)}</section>'
        for sid, num, t, blocks in sections
    )
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>
{CSS.read_text()}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <p class="eyebrow">GSD Core · Project Runbook</p>
    <h1>{html.escape(title)}</h1>
    <p class="lede">{inline(lede)}</p>
    <div class="meta">{meta_html}</div>
    <p class="sub">{inline(note)}</p>
    <nav class="toc">{toc}</nav>
  </header>
{body}
</div>
</body>
</html>
"""
    OUT.write_text(page)
    print(f"wrote {OUT.name}: {len(sections)} sections, {len(page)} bytes")


if __name__ == "__main__":
    main()
