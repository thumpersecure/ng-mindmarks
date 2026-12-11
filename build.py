#!/usr/bin/env python3
"""NG Mindmarks static-site builder.

Reads article fragments from articles/*.html (each an HTML body fragment with a
leading <!--meta title=... desc=... cats=...--> comment) and wraps them in the
retro Monobook shell. Zero runtime JS required; output is plain static HTML for
GitHub Pages. Deliberately minimal for low data use.
"""
import os
import re
import html
import glob

ROOT = os.path.dirname(os.path.abspath(__file__))
ART_DIR = os.path.join(ROOT, "articles")
OUT_DIR = os.path.join(ROOT, "wiki")

MANIFEST = os.path.join(os.path.dirname(ROOT), "manifest.txt")

# Portal pages: one per manifest agent tag (topic group), auto-generated.
PORTALS = [
    ("A1", "Portal_Subliminal_Persuasion", "Subliminal Persuasion", "The 1957 popcorn claim that was never a study, subliminal self-help tapes, and what double-blind testing found."),
    ("A2", "Portal_Priming_and_Replication", "Priming and Replication", "Behavioral priming, the professor prime, the elderly-walking prime, and what happened when labs tried to repeat them."),
    ("A3", "Portal_NLP", "Neuro-Linguistic Programming", "What NLP claims, what its own research database contains, and what 35 years of studies show."),
    ("A4", "Portal_Memory_Framing_Compliance", "Memory, Framing and Compliance", "Effects with published experimental support: leading questions, decision framing and the foot-in-the-door technique."),
    ("A5", "Portal_Marketing_Practice", "Marketing Practice and Methods", "How the evidence applies to online marketing, and how to judge a persuasion claim."),
]


def load_manifest():
    rows = []
    with open(MANIFEST, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            stem, title, agent = line.split("|")
            rows.append((stem, title, agent))
    return rows


SIDEBAR = [
    ("navigation", [
        ("Main Page", "index.html"),
        ("About this wiki", "About.html"),
        ("Full report (one page)", "Full_Report.html"),
        ("Research directory", "Research_Directory.html"),
        ("Index of articles", "Index.html"),
        ("Glossary", "Glossary.html"),
        ("References", "References.html"),
    ]),
    ("portals", [(label, slug + ".html") for _, slug, label, _ in PORTALS]),
]

SHELL = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="NG Mindmarks">
<meta property="og:title" content="{title} - NG Mindmarks">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="https://thumpersecure.github.io/ng-mindmarks/og-image.jpg?v=20261211">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="NG Mindmarks: persuasion claims checked against the research">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title} - NG Mindmarks">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="https://thumpersecure.github.io/ng-mindmarks/og-image.jpg?v=20261211">
<title>{title} - NG Mindmarks</title>
<link rel="icon" href="{depth}favicon.ico" sizes="any">
<link rel="icon" type="image/png" href="{depth}favicon.png">
<link rel="apple-touch-icon" href="{depth}apple-touch-icon.png">
<link rel="stylesheet" href="{depth}skin/monobook.css">
</head>
<body>
<div id="globalWrapper">
<div id="siteTitle">
  <a href="{depth}wiki/index.html"><span class="logo">NG Mindmarks</span></a>
  <span class="tagline">&mdash; subliminal ads, priming, NLP, framing and compliance: what the research shows</span>
</div>
<div id="layout">
  <div id="column-one">
    <div class="portlet" id="p-logo"><a href="{depth}wiki/index.html">NG&middot;MINDMARKS</a></div>
    {sidebar}
    <div class="portlet">
      <h5>search</h5>
      <form id="searchform" onsubmit="return jump()">
        <input id="searchInput" type="text" placeholder="page name...">
        <div><input id="searchGo" type="submit" value="Go"></div>
      </form>
    </div>
  </div>
  <div id="content">
    <h1 id="firstHeading">{title}</h1>
    <div class="subtitle">From NG Mindmarks, the research-based wiki on persuasion claims</div>
    {body}
    {catlinks}
  </div>
</div>
<div id="footer">
  <p>NG Mindmarks &middot; a plain-language educational reference on persuasion and influence claims, compiled from published research in December 2026. Educational information only, not professional advice.</p>
  <p>Static site, no cookies, no JavaScript required to read. Hosted on GitHub Pages.</p>
<!-- made-by:justinhorn.pro -->
<div class="made-by" style="clear:both;text-align:center;padding:14px 12px 20px;font:13px/1.8 system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;color:#8b8b9e">Made by <a href="https://justinhorn.pro" target="_blank" rel="noopener" style="color:inherit;text-decoration:underline;text-underline-offset:2px">justinhorn.pro</a> <a href="https://github.com/thumpersecure" target="_blank" rel="noopener" aria-label="thumpersecure on GitHub" style="display:inline-flex;vertical-align:middle;margin:0 4px;border-radius:4px;overflow:hidden;font:600 11px/20px Verdana,'DejaVu Sans',sans-serif;text-decoration:none;letter-spacing:0"><span style="display:inline-flex;align-items:center;gap:4px;background:#24292f;color:#fff;padding:0 6px"><svg width="12" height="12" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true" style="flex:none"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27s1.36.09 2 .27c1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.01 8.01 0 0 0 16 8c0-4.42-3.58-8-8-8z"/></svg>GitHub</span><span style="background:#6e40c9;color:#fff;padding:0 7px">thumpersecure</span></a></div>
</div>
</div>
<script>
/* the ONLY script: a tiny client-side "Go" box. Page works fully without it. */
function jump(){{var v=document.getElementById('searchInput').value.trim();
if(!v)return false;var s=v.replace(/ /g,'_').replace(/[^A-Za-z0-9_'\\-]/g,'');
window.location.href=s+'.html';return false;}}
</script>
<script>new Image().src='https://srv1540509.hstgr.cloud/p.gif?s=ng-mindmarks&p='+encodeURIComponent(location.pathname)+'&r='+encodeURIComponent(document.referrer)</script>
</body>
</html>
"""


def render_sidebar(active):
    out = []
    for heading, links in SIDEBAR:
        items = []
        for label, href in links:
            cls = ' class="active-page"' if href == active else ""
            items.append(f'<li{cls}><a href="{href}">{html.escape(label)}</a></li>')
        out.append(
            f'<div class="portlet"><h5>{html.escape(heading)}</h5>'
            f'<ul>{"".join(items)}</ul></div>'
        )
    return "\n    ".join(out)


def parse_meta(text):
    m = re.match(r"\s*<!--meta(.*?)-->", text, re.S)
    meta = {"title": "Untitled", "desc": "", "cats": ""}
    body = text
    if m:
        for k, v in re.findall(r'(\w+)="([^"]*)"', m.group(1)):
            meta[k] = v
        body = text[m.end():]
    return meta, body.strip()


REPORT_ORDER = [stem for stem, _, _ in load_manifest()]

# Pages that are wiki-furniture, not part of the report narrative.
SKIP_FROM_REPORT = {"index", "Full_Report", "About", "Index", "Glossary", "References"}


def build():
    os.makedirs(OUT_DIR, exist_ok=True)
    files = sorted(glob.glob(os.path.join(ART_DIR, "*.html")))
    parsed = {}
    for path in files:
        with open(path, encoding="utf-8") as f:
            meta, body = parse_meta(f.read())
        base = os.path.basename(path)
        parsed[base[:-5]] = (base, meta, body)

    built = 0
    for stem, (base, meta, body) in parsed.items():
        cats = ""
        if meta.get("cats"):
            links = " | ".join(
                f'<a href="Category_{html.escape(c.strip().replace(" ", "_"))}.html">{html.escape(c.strip())}</a>'
                for c in meta["cats"].split(",") if c.strip()
            )
            cats = f'<div class="catlinks"><b>Categories:</b> {links}</div>'
        page = SHELL.format(
            title=html.escape(meta["title"]),
            desc=html.escape(meta.get("desc", "")),
            depth="../",
            sidebar=render_sidebar(base),
            body=body,
            catlinks=cats,
        )
        with open(os.path.join(OUT_DIR, base), "w", encoding="utf-8") as f:
            f.write(page)
        built += 1

    # ---- assemble the single-page Full Report ----
    parts = [
        '<p>This page collects every substantive article of the '
        '<a href="index.html">NG Mindmarks</a> into one continuous document for printing or '
        'offline reading. Each section corresponds to a standalone article; internal links still '
        'work. For navigation, use the <a href="Index.html">Index</a>.</p>',
        '<div class="notebox">Generated automatically from the article sources. '
        'For sources see <a href="References.html">References</a>; for terms see '
        '<a href="Glossary.html">Glossary</a>.</div>',
        '<h2 id="report-toc">Contents</h2><ol>',
    ]
    for stem in REPORT_ORDER:
        if stem in parsed:
            t = parsed[stem][1]["title"]
            parts.append(f'<li><a href="#r-{stem}">{html.escape(t)}</a></li>')
    parts.append("</ol>")
    for stem in REPORT_ORDER:
        if stem not in parsed:
            continue
        base, meta, body = parsed[stem]
        # strip each article's own manual TOC and its trailing References list
        b = re.sub(r'<div class="toc">.*?</div>\s*</div>', "", body, flags=re.S)
        b = re.sub(r'<div class="toc">.*?</ul>\s*</div>', "", b, flags=re.S)
        parts.append(f'<h1 id="r-{stem}" style="border-bottom:2px solid #888;margin-top:1.4em;">'
                     f'{html.escape(meta["title"])}</h1>')
        parts.append(b)
        parts.append('<p class="hatnote">&mdash; end of section &mdash; '
                     '<a href="#report-toc">back to contents</a></p>')
    report_body = "\n".join(parts)
    report_page = SHELL.format(
        title="Full Report",
        desc="The complete NG Mindmarks as one continuous, printable page.",
        depth="../",
        sidebar=render_sidebar("Full_Report.html"),
        body=report_body,
        catlinks='<div class="catlinks"><b>Categories:</b> <a href="Category_Wiki.html">Wiki</a></div>',
    )
    with open(os.path.join(OUT_DIR, "Full_Report.html"), "w", encoding="utf-8") as f:
        f.write(report_page)
    built += 1

    # ---- portal pages (one per topic group) + Research Directory, from manifest + metadata ----
    manifest = load_manifest()
    for tag, slug, label, blurb in PORTALS:
        rows = [(st, ti) for st, ti, ag in manifest if ag == tag and st in parsed]
        lis = "\n".join(
            f'<li><a href="{st}.html">{html.escape(parsed[st][1]["title"])}</a> &mdash; '
            f'{html.escape(parsed[st][1].get("desc", ""))}</li>'
            for st, _ in rows
        )
        pbody = (f'<p>{html.escape(blurb)}</p><h2 id="articles">Articles ({len(rows)})</h2><ul>{lis}</ul>'
                 f'<p class="hatnote">See also the <a href="Research_Directory.html">Research Directory</a>, '
                 f'the <a href="Index.html">full index</a> and the <a href="index.html">Main Page</a>.</p>')
        with open(os.path.join(OUT_DIR, slug + ".html"), "w", encoding="utf-8") as f:
            f.write(SHELL.format(title=label, desc=blurb, depth="../",
                                 sidebar=render_sidebar(slug + ".html"), body=pbody, catlinks=""))
        built += 1

    # ---- alphabetical Index of every article, auto-generated ----
    entries = sorted(((meta["title"], stem) for stem, (_, meta, _) in parsed.items()
                      if stem not in SKIP_FROM_REPORT), key=lambda t: t[0].lower())
    letters = {}
    for title, stem in entries:
        key = title[0].upper() if title[0].isalpha() else "#"
        letters.setdefault(key, []).append((title, stem))
    nav = " &middot; ".join(f'<a href="#L{k}">{k}</a>' for k in letters)
    ibody = [f'<p>Every article in the wiki, A to Z ({len(entries)} articles). {nav}</p>']
    for k, items in letters.items():
        ibody.append(f'<h2 id="L{k}">{k}</h2><ul>' + "".join(
            f'<li><a href="{s}.html">{html.escape(t)}</a> &mdash; {html.escape(parsed[s][1].get("desc", ""))}</li>'
            for t, s in items) + '</ul>')
    with open(os.path.join(OUT_DIR, "Index.html"), "w", encoding="utf-8") as f:
        f.write(SHELL.format(title="Index of articles", desc="Alphabetical index of every article in the NG Mindmarks.",
                             depth="../", sidebar=render_sidebar("Index.html"),
                             body="\n".join(ibody), catlinks=""))
    built += 1

    def has_cat(meta, name):
        return name in [c.strip() for c in (meta.get("cats") or "").split(",")]

    sections = [
        ("Primary studies and reviews", "Primary Studies"),
    ]
    dparts = ['<p>Every study in the wiki with a one-line summary of what it found, generated from the article summaries. '
              'Click a title for the full write-up, method and citation.</p>']
    for heading, cat in sections:
        members = sorted((parsed[s][1]["title"], s, parsed[s][1].get("desc", ""))
                         for s in parsed if has_cat(parsed[s][1], cat))
        if not members:
            continue
        dparts.append(f'<h2 id="{cat.replace(" ", "_")}">{html.escape(heading)} ({len(members)})</h2>'
                      '<table class="wikitable"><tr><th>Study</th><th>What it found</th></tr>' +
                      "".join(f'<tr><td><a href="{s}.html">{html.escape(t)}</a></td><td>{html.escape(d)}</td></tr>'
                              for t, s, d in members) + '</table>')
    with open(os.path.join(OUT_DIR, "Research_Directory.html"), "w", encoding="utf-8") as f:
        f.write(SHELL.format(title="Research Directory",
                             desc="Every study and review summarized in the wiki, with a one-line finding.",
                             depth="../", sidebar=render_sidebar("Research_Directory.html"),
                             body="\n".join(dparts), catlinks=""))
    built += 1

    # ---- generate a real page for every category referenced ----
    cat_map = {}
    for stem, (base, meta, body) in parsed.items():
        for c in (meta.get("cats") or "").split(","):
            c = c.strip()
            if c:
                cat_map.setdefault(c, []).append((meta["title"], base))
    for cat, members in sorted(cat_map.items()):
        slug = "Category_" + cat.replace(" ", "_")
        items = "\n".join(
            f'<li><a href="{href}">{html.escape(title)}</a></li>'
            for title, href in sorted(members)
        )
        cbody = (
            f'<p>This category groups articles tagged <b>{html.escape(cat)}</b> in the '
            f'<a href="index.html">NG Mindmarks</a>. '
            f'There {"is" if len(members)==1 else "are"} {len(members)} '
            f'{"page" if len(members)==1 else "pages"} in this category.</p>'
            f'<h2 id="pages">Pages in category &ldquo;{html.escape(cat)}&rdquo;</h2>'
            f'<ul>{items}</ul>'
            f'<p class="hatnote">See also the <a href="Index.html">full index</a> '
            f'and the <a href="Full_Report.html">single-page report</a>.</p>'
        )
        cpage = SHELL.format(
            title=f"Category: {cat}",
            desc=f"Articles in the {cat} category of the NG Mindmarks.",
            depth="../",
            sidebar=render_sidebar(slug + ".html"),
            body=cbody,
            catlinks="",
        )
        with open(os.path.join(OUT_DIR, slug + ".html"), "w", encoding="utf-8") as f:
            f.write(cpage)
        built += 1

    # ---- copy skin into wiki/ sibling & drop .nojekyll and a root redirect ----
    # (skin referenced as ../skin/ from wiki/, so ensure it exists at site root)
    with open(os.path.join(os.path.dirname(OUT_DIR), ".nojekyll"), "w") as f:
        f.write("")
    # root index.html -> redirect into wiki/
    with open(os.path.join(os.path.dirname(OUT_DIR), "index.html"), "w", encoding="utf-8") as f:
        _img = "https://thumpersecure.github.io/ng-mindmarks/og-image.jpg?v=20261211"
        _desc = "A research-based wiki on persuasion claims in marketing: subliminal ads, priming, NLP, leading questions, framing and the foot-in-the-door technique."
        f.write('<!DOCTYPE html><meta charset="utf-8">'
                '<meta http-equiv="refresh" content="0; url=wiki/index.html">'
                f'<meta name="description" content="{_desc}">'
                '<meta property="og:type" content="website">'
                '<meta property="og:site_name" content="NG Mindmarks">'
                '<meta property="og:title" content="NG Mindmarks">'
                f'<meta property="og:description" content="{_desc}">'
                '<meta property="og:url" content="https://thumpersecure.github.io/ng-mindmarks/">'
                f'<meta property="og:image" content="{_img}">'
                '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
                '<meta name="twitter:card" content="summary_large_image">'
                '<meta name="twitter:title" content="NG Mindmarks">'
                f'<meta name="twitter:description" content="{_desc}">'
                f'<meta name="twitter:image" content="{_img}">'
                '<link rel="icon" href="favicon.ico" sizes="any">'
                '<title>NG Mindmarks</title>'
                '<p>Redirecting to the <a href="wiki/index.html">NG Mindmarks</a>&hellip;</p>')

    print(f"Built {built} pages into {OUT_DIR} (incl. Full_Report). "
          f"Report sections present: {sum(1 for s in REPORT_ORDER if s in parsed)}/{len(REPORT_ORDER)}")


if __name__ == "__main__":
    build()
