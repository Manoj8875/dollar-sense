#!/usr/bin/env python3
"""Build the Wealth Sense static site (flat HTML) from the 15 markdown posts."""
import os, re, html

SRC = os.path.expanduser("~/workspace/blogger-dollar-sense/posts")
OUT = os.path.expanduser("~/workspace/github-tools/dollar-sense")
os.makedirs(OUT, exist_ok=True)

CSS = """
body{font-family:Georgia,serif;max-width:680px;margin:0 auto;padding:24px 18px;color:#222;line-height:1.7;background:#fff}
a{color:#0b5fff;text-decoration:none} a:hover{text-decoration:underline}
header{border-bottom:3px solid #0b5fff;padding-bottom:12px;margin-bottom:24px}
header h1{margin:0;font-size:32px} header p{margin:4px 0 0;color:#555}
h1{font-size:28px;line-height:1.3} h2{font-size:22px;margin-top:32px}
ul{padding-left:22px} li{margin-bottom:6px}
.post-list{list-style:none;padding:0} .post-list li{margin:14px 0;font-size:18px}
.post-list small{color:#777;display:block;font-size:14px}
footer{border-top:1px solid #ddd;margin-top:40px;padding-top:12px;color:#777;font-size:14px}
.back{font-size:15px}
"""

# AdSense verification snippet (added 2026-12-10, pub-9259862914768958)
ADSENSE_SNIPPET = '<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9259862914768958" crossorigin="anonymous"></script>'

# GoatCounter analytics (added 2026-12-10, free, privacy-friendly, no cookies)
# Site code "wealthsense" — account must exist at wealthsense.goatcounter.com
GOATCOUNTER_SNIPPET = '<script data-goatcounter="https://wealthsense.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>'

def inline(text):
    text = html.escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)
    return text

def md_to_html(md):
    lines = md.splitlines()
    out, para, in_list = [], [], False
    def flush_para():
        nonlocal para
        if para:
            out.append("<p>" + " ".join(inline(l) for l in para) + "</p>")
            para = []
    for line in lines:
        line = line.rstrip()
        if not line.strip():
            flush_para()
            if in_list:
                out.append("</ul>"); in_list = False
            continue
        m = re.match(r"^(#{1,3})\s+(.*)", line)
        if m:
            flush_para()
            if in_list:
                out.append("</ul>"); in_list = False
            level = len(m.group(1))
            out.append(f"<h{level}>" + inline(m.group(2)) + f"</h{level}>")
        elif line.strip().startswith("- "):
            flush_para()
            if not in_list:
                out.append("<ul>"); in_list = True
            out.append("<li>" + inline(line.strip()[2:]) + "</li>")
        else:
            para.append(line.strip())
    flush_para()
    if in_list:
        out.append("</ul>")
    return "\n".join(out)

def page(title, body, extra_head=""):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} — Wealth Sense</title>
<meta name="description" content="Simple, practical personal finance tips for everyday Americans.">
{ADSENSE_SNIPPET}
{GOATCOUNTER_SNIPPET}
<style>{CSS}</style>
{extra_head}
</head>
<body>
{body}
</body>
</html>
"""

posts = []
for fname in sorted(os.listdir(SRC)):
    if not fname.endswith(".md"):
        continue
    num = fname[:2]
    with open(os.path.join(SRC, fname), encoding="utf-8") as f:
        md = f.read()
    title = md.splitlines()[0].lstrip("# ").strip()
    body_html = md_to_html(md)
    # drop the h1 title from body (page template adds its own)
    body_html = re.sub(r"^<h1>.*?</h1>\n?", "", body_html, count=1)
    post_html = page(
        title,
        f'<p class="back"><a href="index.html">&larr; All posts</a></p>\n'
        f"<header><h1>{html.escape(title)}</h1></header>\n"
        f"{body_html}\n"
        f'<footer><p>Wealth Sense — simple, practical money tips. '
        f"Content is educational, not financial advice.</p>"
        f'<p><a href="index.html">&larr; Back to all posts</a></p></footer>',
    )
    out_name = f"post-{num}.html"
    with open(os.path.join(OUT, out_name), "w", encoding="utf-8") as f:
        f.write(post_html)
    posts.append((num, title, out_name))
    print(f"{out_name}: {title}")

items = "\n".join(
    f'<li><a href="{fn}">{html.escape(t)}</a></li>' for _, t, fn in posts
)
index_html = page(
    "Wealth Sense",
    f"<header><h1>Wealth Sense</h1>"
    f"<p>Simple, practical money tips for everyday Americans — budgeting, saving, debt payoff and beginner investing. No jargon, just what works.</p></header>\n"
    f"<h2>Free tools</h2>\n"
    f'<p><a href="tools/budget-planner.html"><strong>50/30/20 Budget Planner</strong></a> — split your take-home pay into Needs, Wants and Savings. Free, no sign-up, your numbers never leave your browser.</p>\n'
    f'<p><a href="tools/debt-payoff-planner.html"><strong>Debt Payoff Planner</strong></a> — snowball vs avalanche, your debt-free date, total interest, and a month-by-month payoff schedule. Free, no sign-up, your numbers never leave your browser.</p>\n'
    f"<h2>All posts</h2>\n<ul class=\"post-list\">\n{items}\n</ul>\n"
    f"<footer><p>Wealth Sense — helping everyday Americans make sense of money. "
    f"Content is educational, not financial advice.</p></footer>",
)
with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
    f.write(index_html)

with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8") as f:
    f.write(
        "# Wealth Sense\n\nSimple, practical personal finance blog for a USA audience — "
        "budgeting, saving, debt payoff and beginner investing.\n\n"
        "Live site: https://manoj8875.github.io/dollar-sense/\n\n"
        "Built with plain HTML (no framework). Posts are original writing.\n"
    )
with open(os.path.join(OUT, ".nojekyll"), "w") as f:
    f.write("")

print(f"\nBuilt {len(posts)} post pages + index.html in {OUT}")
