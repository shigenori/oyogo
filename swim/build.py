#!/usr/bin/env python3
"""content/ の本文を共通のヘッダーとフッターで包み、公開用の HTML を ../docs/swim/ に書き出す。

使い方: python3 swim/build.py
  content/<lang>/<page>.html  →  docs/swim/<lang>/index.html（page が index のとき）または docs/swim/<lang>/<page>/index.html
  assets/ と index.html（言語を見て振り分ける入口）は、そのまま docs/swim/ へ写す。
本文の1行目は「<!-- title: … | description: … -->」。運営者名・連絡先・施行日は site.json から入れる。
"""
import html
import json
import pathlib
import re
import shutil

ROOT = pathlib.Path(__file__).parent
OUT = ROOT.parent / "docs" / "swim"
SITE = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
PAGES = ["index", "privacy", "terms", "support"]

LAYOUT = """<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:type" content="website">
<link rel="icon" href="{root}assets/icon.png">
<link rel="apple-touch-icon" href="{root}assets/icon.png">
<link rel="alternate" hreflang="{other}" href="{other_href}">
<link rel="stylesheet" href="{root}assets/style.css?v=7">
{analytics}</head>
<body>
<header class="site-header"><div class="wrap">
<a class="brand" href="{home}"><img src="{root}assets/icon.png" alt="" width="40" height="40">{app}</a>
<a class="lang" href="{other_href}" lang="{other}" hreflang="{other}">{other_label}</a>
</div></header>
<main>
{body}
</main>
<footer class="site-footer"><div class="wrap">
<nav aria-label="{nav_label}">
<a href="{home}">{app}</a>
<a href="{home}privacy/">{t_privacy}</a>
<a href="{home}terms/">{t_terms}</a>
<a href="{home}support/">{t_support}</a>
</nav>
<p>© {year} {operator}</p>
<p>{trademark}</p>
</div></footer>
{banner}</body>
</html>
"""


# 計測の同意バー。紹介ページにだけ入れ、ヨーロッパの人にだけ analytics.js が表示する。
BANNER = """<section class="consent" data-consent-banner aria-label="{label}" hidden>
<p>{text} <a href="privacy/#website">{t_privacy}</a></p>
<div class="consent-buttons">
<button type="button" data-consent="denied">{deny}</button>
<button type="button" data-consent="granted">{allow}</button>
</div>
</section>
"""


def analytics_tag(page, root):
    """計測するのは紹介ページだけ。ポリシーには選び直しのためだけに入れ（測定IDなし）、規約とサポートには入れない。"""
    if page not in ("index", "privacy"):
        return ""
    data = f' data-id="{html.escape(SITE["analytics_id"])}"' if page == "index" else ""
    return f'<script src="{root}assets/analytics.js?v=1"{data}></script>\n'


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    shutil.copytree(ROOT / "assets", OUT / "assets", ignore=shutil.ignore_patterns(".DS_Store"))
    shutil.copy(ROOT / "index.html", OUT / "index.html")
    for lang, strings in SITE["languages"].items():
        other = "en" if lang == "ja" else "ja"
        for page in PAGES:
            source = (ROOT / "content" / lang / f"{page}.html").read_text(encoding="utf-8")
            head = re.match(r"<!-- title: (.*?) \| description: (.*?) -->\n", source)
            assert head, f"{lang}/{page}: 1行目に title と description が要る"
            depth = 1 if page == "index" else 2
            root = "../" * depth
            home = "./" if page == "index" else "../"
            tail = "" if page == "index" else f"{page}/"
            values = {
                "contact": SITE["contact"],
                "operator": SITE["operator"],
                "effective": strings["privacy_effective" if page == "privacy" else "effective"],
                "app": strings["app"],
                "root": root,
            }
            body = source[head.end():]
            for key, value in values.items():
                body = body.replace("{{" + key + "}}", html.escape(value))
            left = re.findall(r"\{\{.*?\}\}", body)
            assert not left, f"{lang}/{page}: 置き換えられなかった印 {left}"
            out = LAYOUT.format(
                lang=lang, title=html.escape(head.group(1)), description=html.escape(head.group(2)),
                root=root, home=home, other=other, other_href=f"{root}{other}/{tail}",
                other_label=SITE["languages"][other]["label"], body=body.strip(),
                app=html.escape(strings["app"]), nav_label=strings["nav"],
                t_privacy=strings["privacy"], t_terms=strings["terms"], t_support=strings["support"],
                year=SITE["year"], operator=html.escape(SITE["operator"]), trademark=strings["trademark"],
                analytics=analytics_tag(page, root),
                banner=BANNER.format(t_privacy=strings["privacy"], **strings["consent"]) if page == "index" else "",
            )
            target = OUT / lang / tail / "index.html"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(out, encoding="utf-8")
            print("wrote", target.relative_to(OUT.parent.parent))


REDIRECT = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="icon" href="../assets/icon.png">
<link rel="stylesheet" href="../assets/style.css?v=7">
<script>
  // 端末の言語が日本語なら日本語のページへ、それ以外は英語のページへ進む（アプリや App Store からは、言語を決めないこの URL を開く）。
  var ja = (navigator.languages || [navigator.language || ""]).some(function (l) {{ return /^ja\\b/i.test(l); }});
  location.replace(ja ? "../ja/{destination}" : "../en/{destination}");
</script>
</head>
<body>
<main class="doc"><div class="wrap">
<h1>{title}</h1>
<p><a href="../ja/{destination}" lang="ja">日本語</a> · <a href="../en/{destination}">English</a></p>
</div></main>
</body>
</html>
"""


def build_redirects():
    """言語を決めない入口（swim/<page>/）。開いた端末の言語で ja/ か en/ へ進む。"""
    for page in PAGES:
        if page == "index":
            continue
        title = " / ".join(SITE["languages"][lang][page] for lang in ("ja", "en"))
        target = OUT / page / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(REDIRECT.format(title=html.escape(title), destination=f"{page}/"), encoding="utf-8")
        print("wrote", target.relative_to(OUT.parent.parent))


if __name__ == "__main__":
    if SITE["analytics_id"] == "G-XXXXXXXXXX":
        print("注意: 測定IDが仮のまま。公開しない")
    build()
    build_redirects()
