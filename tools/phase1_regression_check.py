#!/usr/bin/env python3
"""Phase 1 regression check.
Usage: check.py <baseline_dir> <built_dir> <live_dir> <sitemap_of_baseline>
Compares the Jekyll build against the baseline (main) and the live site."""
import sys, os, re, difflib, hashlib, json
from html.parser import HTMLParser

base, built, live, sitemap = sys.argv[1:5]
CONS = lambda p: p in {"services.html","consulting.html","audit/index.html","quantalpha/index.html"} or p.startswith("consulting/")

def rd(d, p):
    fp = os.path.join(d, p)
    return open(fp, "rb").read() if os.path.exists(fp) else None

def meta(html):
    s = html.decode("utf-8", "replace")
    t = re.search(r"<title>(.*?)</title>", s, re.S)
    c = re.search(r'<link[^>]*rel=["\']canonical["\'][^>]*>', s)
    d = re.search(r'<meta[^>]*name=["\']description["\'][^>]*>', s)
    r = re.findall(r'<meta[^>]*name=["\']robots["\'][^>]*>', s)
    head = s[: s.find("</head>")] if "</head>" in s else s
    return dict(title=t.group(1) if t else None, canonical=c.group(0) if c else None,
                description=d.group(0) if d else None, robots=r, head=head)

class Text(HTMLParser):
    def __init__(s):
        super().__init__(); s.parts=[]; s.skip=0
    def handle_starttag(s, tag, a):
        if tag in ("script","style","noscript"): s.skip += 1
    def handle_endtag(s, tag):
        if tag in ("script","style","noscript") and s.skip: s.skip -= 1
    def handle_data(s, d):
        if not s.skip and d.strip(): s.parts.append(" ".join(d.split()))

def text_of(fragment):
    p = Text(); p.feed(fragment); return p.parts

def split_chrome(html):
    """Return (head, body_between_nav_and_footer, tail_after_footer, nav, footer)."""
    s = html.decode("utf-8")
    ns = re.search(r"<nav\b", s)
    if not ns: return None
    ns = ns.start(); ne = s.index("</nav>", ns) + 6
    fo = re.search(r"<footer\b", s[ne:])
    if fo:
        fs = ne + fo.start(); fe = s.index("</footer>", fs) + 9
    else:
        dv = re.search(r'<div class="footer"', s[ne:])
        if dv:
            fs = ne + dv.start(); fe = s.index("</div>", fs) + 6
        else:
            fs = fe = len(s)
    return s[:ns], s[ne:fs], s[fe:], s[ns:ne], s[fs:fe]

urls = re.findall(r"<loc>https://particulatellc\.com(/[^<]*)</loc>", open(sitemap).read())
def path_for(u):
    return (u.lstrip("/") + "index.html") if u.endswith("/") else u.lstrip("/")

pages = []
for root, _, fs in os.walk(base):
    for f in fs:
        rel = os.path.relpath(os.path.join(root, f), base)
        if rel.startswith(".git"): continue
        pages.append(rel)
pages.sort()

rows = []; problems = []
print(f"Sitemap URLs in baseline: {len(urls)}")
for u in urls:
    p = path_for(u)
    b = rd(built, p)
    print(f"  {'OK ' if b else 'MISSING'} {u}  ({len(b) if b else 0} bytes)")
    if not b: problems.append(f"missing {u}")

print("\nFile-by-file comparison (built vs baseline main, built vs live):")
for p in pages:
    a = rd(base, p); b = rd(built, p); l = rd(live, p)
    if b is None:
        if p == "README.md":
            print(f"  {p}: not published (excluded on purpose)"); continue
        problems.append(f"{p} missing from build"); print(f"  {p}: MISSING FROM BUILD"); continue
    same_main = a == b
    live_note = "n/a (not served)" if l is None else ("same as live" if l == b else ("live==main, build differs" if l == a else "live differs from main"))
    if not p.endswith(".html"):
        print(f"  {p}: {'byte-identical to main' if same_main else 'DIFFERS from main'}; {live_note}")
        if not same_main: problems.append(f"{p} differs")
        continue
    ma, mb = meta(a), meta(b)
    checks = {k: ma[k] == mb[k] for k in ("title", "canonical", "description", "robots", "head")}
    pa, pb = split_chrome(a), split_chrome(b)
    if pb and CONS(p):
        # the shared footer's <style> block sits just before <footer>; exclude it from the body comparison
        pb = (pb[0], re.sub(r"\n?[ \t]*<style>\n  footer\.hub-footer\{.*?</style>", "", pb[1], flags=re.S)) + tuple(pb[2:])
    body_same = None; body_text_same = None
    if pa and pb:
        body_same = pa[1].rstrip() == pb[1].rstrip()
        body_text_same = text_of(pa[1]) == text_of(pb[1])
        tail_same = pa[2] == pb[2]
    else:
        body_same = a == b; body_text_same = body_same; tail_same = body_same
    kind = "consulting" if CONS(p) else "other"
    status = "byte-identical" if same_main else "changed"
    print(f"  {p} [{kind}]: {status}; head {'same' if checks['head'] else 'DIFF'}; title {'same' if checks['title'] else 'DIFF'}; "
          f"canonical {'same' if checks['canonical'] else 'DIFF'}; description {'same' if checks['description'] else 'DIFF'}; robots {'same' if checks['robots'] else 'DIFF'}; "
          f"body markup {'same' if body_same else 'DIFF'}; body text {'same' if body_text_same else 'DIFF'}; after-footer {'same' if tail_same else 'DIFF'}; {live_note}")
    if not all(checks.values()) or not body_same or not tail_same: problems.append(f"{p} regression")
    if kind == "other" and not same_main: problems.append(f"{p} non-consulting page changed")
    if l is not None and l != a: problems.append(f"{p} live differs from main")
    rows.append((p, kind, same_main))

extra = []
for root, _, fs in os.walk(built):
    for f in fs:
        rel = os.path.relpath(os.path.join(root, f), built)
        if rel not in pages: extra.append(rel)
print("\nExtra files in build:", extra or "none")

# consulting chrome details
print("\nConsulting pages: nav/footer replacement details")
for p, kind, same in rows:
    if kind != "consulting": continue
    a = rd(base, p).decode(); b = rd(built, p).decode()
    pa, pb = split_chrome(a.encode()), split_chrome(b.encode())
    import posixpath
    def norm(h, p):
        if h.startswith(("mailto:", "http", "#")): return h
        base_dir = "/" + posixpath.dirname(p) + "/"
        full = h if h.startswith("/") else posixpath.normpath(posixpath.join(base_dir, h))
        if not posixpath.splitext(full)[1] and not full.endswith("/"): full += "/"
        return full
    old_links = set(norm(x, p) for x in re.findall(r'href="([^"]+)"', pa[3] + pa[4]))
    new_links = set(norm(x, p) for x in re.findall(r'href="([^"]+)"', pb[3] + pb[4]))
    lost = sorted(x for x in old_links - new_links if not x.startswith("#"))
    notes_kept = all(n in b for n in [])
    print(f"  {p}: shared nav={'hub-nav' in pb[3]}, shared footer={'hub-footer' in pb[4]}, links only in old nav/footer: {lost}")

print("\nPROBLEMS:" , problems or "none")
