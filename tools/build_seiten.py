#!/usr/bin/env python3
"""
Richard Atelier — Generator für den Bereich „Das Gesamtkonzept“.

Liest content/seiten/sections.json (Struktur) und content/seiten/de/*.md (Texte) und erzeugt:
  /gesamtkonzept/                       Hub
  /gesamtkonzept/<bereich>/             Bereichsübersichten
  /gesamtkonzept/<bereich>/<seite>/     Einzelseiten
sowie Sitemap-Einträge, einen llms.txt-Abschnitt und den Menüpunkt „Gesamtkonzept“
auf allen deutschen Seiten.

Dateinamen der Texte:  content/seiten/de/_hub.md  und  content/seiten/de/<bereich>--<seite>.md
Frontmatter: title, description, lede, hero (optional), hero_alt, magazin (Komma-Liste von Magazin-Slugs),
             leistung (optional, z. B. /einbaukuechen/), cta (gesamtkonzept|gewerbe|wohnen|kueche|bad)

Aufruf:  python3 tools/build_seiten.py           (alles bauen)
         python3 tools/build_seiten.py --check   (nur prüfen)
Verwendet die Seitenbausteine aus tools/build_magazin.py, damit beide Bereiche gleich aussehen.
"""
import json, os, re, sys, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_magazin as bm

bm.CHECK_ONLY = "--check" in sys.argv
ROOT, SITE = bm.ROOT, bm.SITE
esc, inline = bm.esc, bm.inline
CONTENT = os.path.join(ROOT, "content", "seiten")
BASE = "/gesamtkonzept/"
TODAY = datetime.date.today().isoformat()
T = bm.T["de"]
DEFAULT_HERO = "homepage-hero.jpg"
LEISTUNG_TITLE = {"/einbaukuechen/": "Einbauküchen", "/badrenovierung/": "Badrenovierung", "/einbauschraenke/": "Einbauschränke & Ankleiden",
                  "/gastronomie/": "Gewerbliche Räume", "/referenzen/": "Referenzen", "/team/": "Richard — der Kurator", "/termin/": "Erstgespräch buchen"}

# ------------------------------------------------------------------ Laden

def load():
    cfg = json.load(open(os.path.join(CONTENT, "sections.json"), encoding="utf-8"))
    pages, problems = {}, []
    for sec in cfg["sections"]:
        for slug, nav, brief in sec["pages"]:
            key = f"{sec['key']}--{slug}"
            p = os.path.join(CONTENT, "de", key + ".md")
            url = f"{BASE}{sec['path']}/{slug}/"
            entry = dict(key=key, sec=sec, slug=slug, nav=nav, brief=brief, url=url, file=p, meta=None, body="")
            if os.path.exists(p):
                try:
                    entry["meta"], entry["body"] = bm.parse_frontmatter(bm.read(p), p)
                except ValueError as e:
                    problems.append(str(e))
            else:
                problems.append(f"fehlt: content/seiten/de/{key}.md")
            pages[key] = entry
    hub = None
    hp = os.path.join(CONTENT, "de", "_hub.md")
    if os.path.exists(hp):
        hub = bm.parse_frontmatter(bm.read(hp), hp)
    else:
        problems.append("fehlt: content/seiten/de/_hub.md")
    return cfg, pages, hub, problems

def mag_articles():
    d = os.path.join(ROOT, "content", "magazin", "de")
    out = {}
    for fn in os.listdir(d):
        if fn.endswith(".md"):
            m, _ = bm.parse_frontmatter(bm.read(os.path.join(d, fn)), fn)
            s = m.get("slug") or fn[:-3]
            out[s] = m
    return out

# ------------------------------------------------------------------ Bausteine

def linkmap(url):
    return url

def lang_links_fallback(url):
    return {"de": (url, False), "en": ("/en/", True), "it": ("/it/", True), "es": ("/es/", True)}

def head(title, desc, url, image, ld, noindex=False):
    h = bm.head_block("de", title, desc, url, image, [("de", url)], ld, noindex=noindex)
    # kein Magazin-Feed auf diesen Seiten
    h = re.sub(r'\n  <link rel="alternate" type="application/rss\+xml"[^>]*>', "", h)
    return h

def hero_of(entry):
    hero = (entry["meta"] or {}).get("hero") or entry["sec"].get("hero") or DEFAULT_HERO
    if not os.path.exists(os.path.join(ROOT, "assets", "img", hero)):
        hero = entry["sec"].get("hero") or DEFAULT_HERO
    return hero

def card(entry):
    m = entry["meta"] or {}
    return f"""<a class="mag-card" href="{entry['url']}">
  <img src="/assets/img/{hero_of(entry)}" alt="" loading="lazy" width="800" height="500">
  <div class="mag-card-body">
    <span class="mag-card-cat">{esc(entry['sec']['name'])}</span>
    <h3>{esc(entry['nav'])}</h3>
    <p>{esc(m.get('description') or entry['brief'])}</p>
  </div>
</a>"""

def section_card(sec, n):
    return f"""<a class="mag-card" href="{BASE}{sec['path']}/">
  <img src="/assets/img/{sec.get('hero') or DEFAULT_HERO}" alt="" loading="lazy" width="800" height="500">
  <div class="mag-card-body">
    <span class="mag-card-cat">{n} Themen</span>
    <h3>{esc(sec['name'])}</h3>
    <p>{esc(sec['intro'])}</p>
  </div>
</a>"""

def crumbs(items):
    parts = [f'<a href="/">{esc(T["crumbs_home"])}</a>']
    for u, label in items:
        parts.append('<span aria-hidden="true">/</span>')
        parts.append(f'<a href="{u}">{esc(label)}</a>' if u else f"<span>{esc(label)}</span>")
    return f'<nav class="mag-crumbs" aria-label="Breadcrumb">{"".join(parts)}</nav>'

def crumbs_ld(items):
    lst = [{"@type": "ListItem", "position": 1, "name": "Richard Atelier", "item": f"{SITE}/"}]
    for i, (u, label) in enumerate(items, start=2):
        lst.append({"@type": "ListItem", "position": i, "name": label, "item": f"{SITE}{u}"})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": lst}

def section_nav(cfg, current_sec=None):
    links = []
    for s in cfg["sections"]:
        cur = ' aria-current="page"' if current_sec and s["key"] == current_sec["key"] else ""
        links.append(f'<a href="{BASE}{s["path"]}/"{cur}>{esc(s["name"])}</a>')
    return f'<nav class="mag-cats" aria-label="Bereiche des Gesamtkonzepts">{"".join(links)}</nav>'

PROVIDER = {"@type": "ProfessionalService", "name": "Richard Atelier", "url": SITE, "telephone": "+43-660-3607188",
            "address": {"@type": "PostalAddress", "streetAddress": "Royerstraße 7", "postalCode": "2482", "addressLocality": "Münchendorf", "addressCountry": "AT"},
            "founder": {"@type": "Person", "name": "Richard Dobrohruschka", "url": f"{SITE}/team/"}}

def render_body(md):
    """Markdown → (intro_html, sections_html_list[(h, html)], faq[(q, a)], toc)"""
    blocks = [b for b in bm.md_to_blocks(md) if not (b[0] == "h" and b[1] == 1)]
    used = set()
    secs, cur = [], {"h": None, "blocks": []}
    for b in blocks:
        if b[0] == "h" and b[1] == 2:
            secs.append(cur); cur = {"h": b[2], "blocks": []}
        else:
            cur["blocks"].append(b)
    secs.append(cur)

    def rb(bl):
        h = []
        for b in bl:
            if b[0] == "h":
                lvl = min(6, max(3, b[1])); a = bm.slugify_anchor(b[2], used)
                h.append(f'<h{lvl} id="{a}">{inline(b[2], linkmap)}</h{lvl}>')
            elif b[0] == "p":
                h.append(f"<p>{inline(b[1], linkmap)}</p>")
            elif b[0] in ("ul", "ol"):
                h.append(f"<{b[0]}>" + "".join(f"<li>{inline(i, linkmap)}</li>" for i in b[1]) + f"</{b[0]}>")
            elif b[0] == "quote":
                h.append("<blockquote>" + "".join(f"<p>{inline(p.replace(chr(10), ' '), linkmap)}</p>" for p in b[1].split("\n\n") if p.strip()) + "</blockquote>")
            elif b[0] == "table":
                h.append(bm.render_table(b[1], linkmap))
            elif b[0] == "hr":
                h.append("<hr>")
        return "\n".join(h)

    intro = rb(secs[0]["blocks"]) if secs[0]["h"] is None else ""
    rest = secs[1:] if secs[0]["h"] is None else secs
    faq, body, toc = [], [], []
    for s in rest:
        if any(s["h"].lower().startswith(x.lower()) for x in T["faq_heads"]):
            q, ans = None, []
            for b in s["blocks"]:
                if b[0] == "h":
                    if q: faq.append((q, ans))
                    q, ans = b[2], []
                elif q and b[0] == "p":
                    ans.append(b[1])
                elif q and b[0] in ("ul", "ol"):
                    ans.append(" ".join(b[1]))
            if q: faq.append((q, ans))
            continue
        a = bm.slugify_anchor(s["h"], used)
        toc.append((a, s["h"]))
        body.append(f'<h2 id="{a}">{inline(s["h"], linkmap)}</h2>\n' + rb(s["blocks"]))
    return intro, body, faq, toc

def faq_block(faq):
    if not faq:
        return "", None
    items = "".join(f'<details><summary>{inline(q, linkmap)}</summary><p class="answer">{inline(" ".join(a), linkmap)}</p></details>' for q, a in faq)
    html_ = f'<section class="mag-faq"><h2 id="haeufige-fragen">Häufige Fragen</h2><div class="lp-faq">{items}</div></section>'
    clean = lambda s: re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", re.sub(r"[*_`]", "", s))
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": clean(q), "acceptedAnswer": {"@type": "Answer", "text": clean(" ".join(a))}} for q, a in faq]}
    return html_, ld

def wrap(title, desc, url, hero, ld, main_html, current="/gesamtkonzept/"):
    h = head(title, desc, url, hero, ld)
    h += bm.chrome_top("de", lang_links_fallback(url), current_menu=current)
    h += main_html
    h += bm.chrome_bottom("de")
    return h

# ------------------------------------------------------------------ Seiten

def build_page(e, cfg, pages, mags):
    m = e["meta"]; sec = e["sec"]
    title = m.get("title") or e["nav"]
    desc = m.get("description") or e["brief"]
    hero = hero_of(e)
    w, h = bm.img_dims(hero)
    intro, body, faq, toc = render_body(e["body"])
    faq_html, faq_ld = faq_block(faq)

    # CTA nach dem zweiten Abschnitt, Magazin-Lesetipps nach dem vierten
    mag_items = []
    for s in [x.strip() for x in (m.get("magazin") or "").split(",") if x.strip()]:
        if s in mags:
            mag_items.append((f"/magazin/{s}/", mags[s].get("title", s), "Magazin"))
    parts = []
    for i, b in enumerate(body):
        parts.append(b)
        if i == 1:
            parts.append(bm.cta_box("de", m.get("cta") or ("gewerbe" if sec["key"] == "gewerbe" else "gesamtkonzept")))
        if i == 3 and mag_items:
            parts.append(bm.read_box("de", mag_items[:3]))
    if len(body) <= 3 and mag_items:
        parts.append(bm.read_box("de", mag_items[:3]))

    toc_html = ""
    if len(toc) >= 3:
        toc_html = '<details class="mag-toc" open><summary>Inhalt</summary><ol>' + "".join(f'<li><a href="#{a}">{inline(t, linkmap)}</a></li>' for a, t in toc) + "</ol></details>"

    leistung = m.get("leistung", "").strip()
    leistung_html = ""
    if leistung:
        leistung_html = f'<p class="mag-form-alt" style="margin-top:1.5rem"><span>Die passende Leistung:</span><a href="{esc(leistung)}">{esc(LEISTUNG_TITLE.get(leistung, leistung))} →</a></p>'

    siblings = [pages[f"{sec['key']}--{s}"] for s, _, _ in sec["pages"] if s != e["slug"]]
    # Querverbindungen: aus anderen Bereichen je eine Seite (deterministisch nach Position)
    idx = [s for s, _, _ in sec["pages"]].index(e["slug"])
    cross = []
    for other in cfg["sections"]:
        if other["key"] == sec["key"]:
            continue
        op = other["pages"][idx % len(other["pages"])]
        cross.append(pages[f"{other['key']}--{op[0]}"])
    pos = [p for p in pages.values() if p["sec"]["key"] == sec["key"]]
    i = pos.index(e)
    prev_e = pos[i - 1] if i > 0 else None
    next_e = pos[i + 1] if i + 1 < len(pos) else None
    pn = '<nav class="mag-prevnext" aria-label="Navigation">'
    pn += f'<a class="prev" href="{prev_e["url"]}"><span>Vorheriges Thema</span><strong>{esc(prev_e["nav"])}</strong></a>' if prev_e else f'<a class="prev" href="{BASE}{sec["path"]}/"><span>Übersicht</span><strong>{esc(sec["name"])}</strong></a>'
    pn += f'<a class="next" href="{next_e["url"]}"><span>Nächstes Thema</span><strong>{esc(next_e["nav"])}</strong></a>' if next_e else f'<a class="next" href="{BASE}"><span>Zurück zum</span><strong>Gesamtkonzept</strong></a>'
    pn += "</nav>"

    cr = [(BASE, "Gesamtkonzept"), (f"{BASE}{sec['path']}/", sec["name"])]
    ld = [{"@context": "https://schema.org", "@type": "WebPage", "name": title, "description": desc, "url": f"{SITE}{e['url']}", "inLanguage": "de",
           "isPartOf": {"@type": "WebSite", "name": "Richard Atelier", "url": SITE},
           "about": {"@type": "Service", "name": f"{e['nav']} — Gesamtkonzept", "serviceType": "Interior Design, Gesamtkonzept", "provider": PROVIDER, "areaServed": ["Wien", "Niederösterreich", "New York"]},
           "author": {"@type": "Person", "name": "Richard Dobrohruschka", "url": f"{SITE}/team/"}},
          crumbs_ld(cr + [(e["url"], e["nav"])])]
    if faq_ld:
        ld.append(faq_ld)

    main = f"""
  <main class="mag-main">
    <article>
      <header class="mag-hero">
        {crumbs(cr)}
        <p class="eyebrow">Gesamtkonzept · {esc(sec['name'])}</p>
        <h1>{inline(title, linkmap)}</h1>
        <p class="mag-meta"><span>Von <a href="/team/">Richard Dobrohruschka</a></span><span>Human-Centered Living Design</span></p>
        <div class="mag-cta-top">{bm.cta_actions("de")}</div>
        <figure class="mag-hero-img"><img src="/assets/img/{hero}" alt="{esc(m.get('hero_alt') or e['nav'])}" width="{w or 1600}" height="{h or 1000}" fetchpriority="high" decoding="async"></figure>
      </header>
      {f'<div class="mag-summary">{inline(m["lede"], linkmap)}</div>' if m.get("lede") else ""}
      {intro}
      {toc_html}
      <div class="mag-body">
        {chr(10).join(parts)}
        {leistung_html}
      </div>
      {faq_html}
      <section class="mag-next-step"><h2>Wie es weitergeht</h2><p>Am Anfang steht ein Gespräch, keine Präsentation. Sie erzählen, wie Sie leben möchten. Richard hört zu und sagt Ihnen ehrlich, was möglich ist.</p><div class="mag-cta-actions">{bm.cta_actions("de")}<a class="mag-btn mag-btn--ghost" href="#anfrage">{esc(T["cta_secondary"])}</a></div></section>
    </article>

    {bm.form_block("de", "gewerbe" if sec["key"] == "gewerbe" else "gesamtkonzept")}

    <h2 class="mag-section-title">Mehr aus „{esc(sec['name'])}“</h2>
    {section_nav(cfg, sec)}
    <div class="mag-grid">{"".join(card(s) for s in siblings[:6])}</div>
    <h2 class="mag-section-title">Wie alles zusammenhängt</h2>
    <div class="mag-grid">{"".join(card(c) for c in cross[:6])}</div>
    {pn}
    <p style="margin-top:2rem"><a class="static-cta" href="{BASE}">Zurück zum Gesamtkonzept</a></p>
  </main>
"""
    return wrap(f"{title} — Richard Atelier", desc, e["url"], hero, ld, main)

def build_section(sec, cfg, pages):
    url = f"{BASE}{sec['path']}/"
    items = [pages[f"{sec['key']}--{s}"] for s, _, _ in sec["pages"]]
    title = f"{sec['name']} — Das Gesamtkonzept — Richard Atelier"
    desc = sec["intro"][:158]
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": sec["name"], "url": f"{SITE}{url}", "description": sec["intro"], "inLanguage": "de",
           "hasPart": [{"@type": "WebPage", "name": i["nav"], "url": f"{SITE}{i['url']}"} for i in items]},
          crumbs_ld([(BASE, "Gesamtkonzept"), (url, sec["name"])])]
    main = f"""
  <main class="mag-main mag-main--wide">
    <header class="mag-index-hero">
      {crumbs([(BASE, "Gesamtkonzept"), (None, sec["name"])])}
      <h1>{sec['h1']}</h1>
      <p>{esc(sec['intro'])}</p>
      <div class="mag-cta-top" style="margin-top:1.4rem">{bm.cta_actions("de")}</div>
      {section_nav(cfg, sec)}
    </header>
    <div class="mag-grid">{"".join(card(i) for i in items)}</div>
    {bm.form_block("de", "gewerbe" if sec["key"] == "gewerbe" else "gesamtkonzept")}
    <p style="margin-top:2rem"><a class="static-cta" href="{BASE}">Zurück zum Gesamtkonzept</a></p>
  </main>
"""
    return url, wrap(title, desc, url, sec.get("hero") or DEFAULT_HERO, ld, main)

def build_hub(hub, cfg, pages):
    meta, body = hub
    url = BASE
    title = meta.get("title", "Das Gesamtkonzept")
    desc = meta.get("description", "")
    hero = meta.get("hero") or DEFAULT_HERO
    w, h = bm.img_dims(hero)
    intro, secs, faq, toc = render_body(body)
    faq_html, faq_ld = faq_block(faq)
    parts = []
    for i, b in enumerate(secs):
        parts.append(b)
        if i == 1:
            parts.append(bm.cta_box("de", "gesamtkonzept"))
    overview = ""
    for sec in cfg["sections"]:
        items = [pages[f"{sec['key']}--{s}"] for s, _, _ in sec["pages"]]
        overview += f'<h2 class="mag-section-title" id="{sec["path"]}">{esc(sec["name"])}</h2><p class="mag-cat-intro">{esc(sec["intro"])} <a href="{BASE}{sec["path"]}/">Alle {len(items)} Themen →</a></p><div class="mag-grid">' + "".join(card(i) for i in items) + "</div>"
    ld = [{"@context": "https://schema.org", "@type": "Service", "name": "Gesamtkonzept — Human-Centered Living Design", "serviceType": "Interior Design, Gesamtkonzept für Wohnung, Haus und Gewerbe",
           "description": desc, "url": f"{SITE}{url}", "provider": PROVIDER, "areaServed": ["Wien", "Niederösterreich", "New York"]},
          crumbs_ld([(url, "Gesamtkonzept")])]
    if faq_ld:
        ld.append(faq_ld)
    main = f"""
  <main class="mag-main mag-main--wide">
    <article>
      <header class="mag-hero">
        {crumbs([(None, "Gesamtkonzept")])}
        <p class="eyebrow">{esc(meta.get('eyebrow', 'Human-Centered Living Design'))}</p>
        <h1>{inline(title, linkmap)}</h1>
        <p class="mag-meta"><span>Von <a href="/team/">Richard Dobrohruschka</a></span><span>Wiener Tischlertradition seit 1935</span></p>
        <div class="mag-cta-top">{bm.cta_actions("de")}</div>
        {section_nav(cfg)}
        <figure class="mag-hero-img"><img src="/assets/img/{hero}" alt="{esc(meta.get('hero_alt', title))}" width="{w or 1600}" height="{h or 1000}" fetchpriority="high" decoding="async"></figure>
      </header>
      {f'<div class="mag-summary">{inline(meta["lede"], linkmap)}</div>' if meta.get("lede") else ""}
      {intro}
      <div class="mag-body">
        {chr(10).join(parts)}
      </div>
    </article>
    <div class="mag-grid">{"".join(section_card(s, len(s["pages"])) for s in cfg["sections"])}</div>
    {overview}
    {faq_html}
    {bm.form_block("de", "gesamtkonzept")}
  </main>
"""
    return url, wrap(f"{title} — Richard Atelier", desc, url, hero, ld, main)

# ------------------------------------------------------------------ Sitemap, llms.txt, Menüs

def update_sitemap(urls):
    p = os.path.join(ROOT, "sitemap.xml")
    sm = bm.read(p)
    blocks = re.findall(r"\s*<url>.*?</url>", sm, re.S)
    keep = [b for b in blocks if f"<loc>{SITE}{BASE}" not in b]
    new = [f'\n  <url>\n    <loc>{SITE}{u}</loc>\n    <lastmod>{TODAY}</lastmod>\n    <xhtml:link rel="alternate" hreflang="de" href="{SITE}{u}"/>\n  </url>' for u in urls]
    headpart = re.sub(r"\s*$", "", sm[:sm.index("<url>")])
    bm.write(p, headpart + "".join(keep) + "".join(new) + "\n</urlset>\n")
    return len(keep), len(new)

def update_llms(cfg, pages, hub):
    p = os.path.join(ROOT, "llms.txt")
    s = bm.read(p)
    if not s.startswith("# Richard Atelier"):
        print("WARNUNG: llms.txt sieht beschädigt aus, wird nicht verändert."); return
    start, end = "<!-- gesamtkonzept:start -->", "<!-- gesamtkonzept:end -->"
    lines = [start, "", "## Das Gesamtkonzept (Philosophie und Leistungsbereich)", "",
             f"[Das Gesamtkonzept]({SITE}{BASE}): {hub[0].get('description', '') if hub else ''}", ""]
    for sec in cfg["sections"]:
        lines.append(f"### {sec['name']}")
        lines.append(f"[Übersicht {sec['name']}]({SITE}{BASE}{sec['path']}/): {sec['intro']}")
        for slug, _, _ in sec["pages"]:
            e = pages[f"{sec['key']}--{slug}"]
            if e["meta"]:
                lines.append(f"- [{e['meta'].get('title', e['nav'])}]({SITE}{e['url']}): {e['meta'].get('description', '')}")
        lines.append("")
    lines.append(end)
    block = "\n".join(lines)
    if start in s and end in s:
        s = s[:s.index(start)] + block + s[s.index(end) + len(end):]
    elif "<!-- magazin:start -->" in s:
        s = s.replace("<!-- magazin:start -->", block + "\n\n<!-- magazin:start -->", 1)
    else:
        s = s.rstrip() + "\n\n" + block + "\n"
    bm.write(p, s)

def update_menus():
    """Menüpunkt „Gesamtkonzept“ vor „Referenzen“ auf allen deutschen Seiten (idempotent)."""
    changed = 0
    for dp, dn, fn in os.walk(ROOT):
        if any(x in dp for x in ("/.git", "/admin", "/content", "/node_modules", "/supabase", "/tools", "/.claude")):
            continue
        for f in fn:
            if not f.endswith(".html"):
                continue
            p = os.path.join(dp, f)
            s = bm.read(p)
            m = re.search(r'<html lang="(\w\w)', s)
            if not m or m.group(1) != "de" or re.search(r'href="(?:/|(?:\.\./)*)gesamtkonzept/">Gesamtkonzept</a>', s):
                continue
            rm = re.search(r'<a href="((?:\.\./)*|/)referenzen/"( aria-current="page")?>Referenzen</a>', s)
            if not rm:
                continue
            new = s.replace(rm.group(0), f'<a href="{rm.group(1)}gesamtkonzept/">Gesamtkonzept</a>\n    {rm.group(0)}', 1)
            if new != s:
                bm.write(p, new); changed += 1
    return changed

# ------------------------------------------------------------------ Main

def main():
    cfg, pages, hub, problems = load()
    mags = mag_articles()
    done = [e for e in pages.values() if e["meta"]]
    print(f"Seiten mit Text: {len(done)} von {len(pages)}")
    valid = {BASE} | {f"{BASE}{s['path']}/" for s in cfg["sections"]} | {x["url"] for x in pages.values()}
    for e in done:
        words = len(re.findall(r"\w+", e["body"]))
        if words < 500:
            problems.append(f"{e['key']}: nur {words} Wörter")
        for s in [x.strip() for x in (e["meta"].get("magazin") or "").split(",") if x.strip()]:
            if s not in mags:
                problems.append(f"{e['key']}: Magazin-Slug unbekannt: {s}")
        for u in re.findall(r"\]\((/[^)\s#]*)", e["body"]):
            if not os.path.exists(os.path.join(ROOT, u.strip("/"), "index.html")) and u not in valid:
                problems.append(f"{e['key']}: Link-Ziel unbekannt: {u}")
    if problems:
        print("Hinweise:"); [print("  -", x) for x in problems]
    if not hub or len(done) < len(pages):
        print("Nicht alle Texte vorhanden — es werden nur vorhandene Seiten gebaut.")

    urls, written = [], 0
    for e in done:
        bm.write(os.path.join(ROOT, e["url"].strip("/"), "index.html"), build_page(e, cfg, pages, mags))
        urls.append(e["url"]); written += 1
    for sec in cfg["sections"]:
        u, h = build_section(sec, cfg, pages)
        bm.write(os.path.join(ROOT, u.strip("/"), "index.html"), h); urls.append(u); written += 1
    if hub:
        u, h = build_hub(hub, cfg, pages)
        bm.write(os.path.join(ROOT, u.strip("/"), "index.html"), h); urls.insert(0, u); written += 1
    kept, new = update_sitemap(urls)
    update_llms(cfg, pages, hub)
    menus = update_menus()
    print(f"Geschrieben: {written} Seiten, Sitemap: {kept} bestehende + {new} Gesamtkonzept-URLs, Menüs ergänzt: {menus}" + (" (CHECK-Modus)" if bm.CHECK_ONLY else ""))

if __name__ == "__main__":
    main()
