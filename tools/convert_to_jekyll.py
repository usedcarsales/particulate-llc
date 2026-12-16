#!/usr/bin/env python3
"""Convert the static particulatellc.com pages on the current branch into Jekyll
pages that use the shared layout. Run from the repo root on a branch checked out
from main (or after merging main). Idempotent: skips files that already have
front matter. Original bytes are read from the working tree."""
import os, re, subprocess, sys

CONSULTING = {
    "services.html", "consulting.html", "audit/index.html", "quantalpha/index.html",
}
def is_consulting(p):
    return p in CONSULTING or p.startswith("consulting/")

SKIP = {"google5c08217c47000287.html"}
def is_hidden(p):
    return any(part.startswith("_") for part in p.split("/"))

def permalink_for(p):
    if p == "index.html":
        return "/"
    if p.endswith("/index.html"):
        return "/" + p[: -len("index.html")]
    return "/" + p

NOTE_PAT = re.compile(r"oversight|not (financial|medical|legal|tax|investment)|disclaimer|not guaranteed|registered in New Jersey|education company|\(\d{3}\) \d{3}-\d{4}", re.I)

def footer_notes(footer_html):
    notes = []
    for m in re.finditer(r"<(p|div)\b[^>]*>.*?</\1>", footer_html, re.S):
        block = m.group(0)
        text = re.sub(r"<[^>]+>", "", block)
        if NOTE_PAT.search(text):
            notes.append(block.strip())
    return notes

files = subprocess.check_output(["git", "ls-files", "*.html"], text=True).split()
for p in files:
    if p in SKIP or is_hidden(p):
        continue
    src = open(p, "rb").read().decode("utf-8")
    if src.startswith("---\n"):
        print("skip (already converted)", p); continue
    key = p.replace("/", "__")
    base = os.path.join("_includes", "parts", key)
    os.makedirs(base, exist_ok=True)
    fm = ["---", "layout: site", f"permalink: {permalink_for(p)}"]
    nav_open = re.search(r"<nav\b", src)
    if not nav_open:
        # redirect stubs: whole document passes through unchanged
        fm += ["passthrough: true", "---", ""]
        open(p, "w", encoding="utf-8").write("\n".join(fm) + src)
        print("passthrough", p); continue
    ns = nav_open.start()
    ne = src.index("</nav>", ns) + len("</nav>")
    head = src[:ns]
    nav = src[ns:ne]
    rest = src[ne:]
    fm += [f"head_part: parts/{key}/head.html"]
    if is_consulting(p):
        fm += ["hub_chrome: true"]
        fo = re.search(r"<footer\b", rest)
        fs = fo.start(); fe = rest.index("</footer>", fs) + len("</footer>")
        body = rest[:fs]; footer = rest[fs:fe]; tail = rest[fe:]
        notes = footer_notes(footer)
        if notes:
            open(os.path.join(base, "footer_notes.html"), "w", encoding="utf-8").write(
                "\n".join('    <div class="hub-footer__note">' + n + "</div>" for n in notes) + "\n")
            fm += [f"footer_notes: parts/{key}/footer_notes.html"]
        open(os.path.join(base, "tail.html"), "w", encoding="utf-8").write(tail)
        fm += [f"tail_part: parts/{key}/tail.html"]
    else:
        fm += ["hub_chrome: false", f"nav_part: parts/{key}/nav.html"]
        open(os.path.join(base, "nav.html"), "w", encoding="utf-8").write(nav)
        fm_footer = re.search(r"<footer\b", rest)
        div_footer = re.search(r'<div class="footer"', rest)
        if fm_footer:
            fs = fm_footer.start(); fe = rest.index("</footer>", fs) + len("</footer>")
        elif div_footer:
            fs = div_footer.start(); fe = rest.index("</div>", fs) + len("</div>")
        else:
            fs = fe = None
        if fs is None:
            body = rest; 
            open(os.path.join(base, "tail.html"), "w", encoding="utf-8").write("")
        else:
            body = rest[:fs]; footer = rest[fs:fe]; tail = rest[fe:]
            open(os.path.join(base, "footer.html"), "w", encoding="utf-8").write(footer)
            fm += [f"footer_part: parts/{key}/footer.html"]
            open(os.path.join(base, "tail.html"), "w", encoding="utf-8").write(tail)
        fm += [f"tail_part: parts/{key}/tail.html"]
    open(os.path.join(base, "head.html"), "w", encoding="utf-8").write(head)
    # Jekyll strips leading whitespace from page content, so the body (which starts
    # with the newline(s) after </nav>) is kept in an include and pulled in verbatim.
    open(os.path.join(base, "body.html"), "w", encoding="utf-8").write(body)
    fm += [f"body_part: parts/{key}/body.html", "---"]
    open(p, "w", encoding="utf-8").write("\n".join(fm) + "\n{% include " + f"parts/{key}/body.html" + " %}\n")
    print("converted", p, "consulting" if is_consulting(p) else "legacy-chrome")
