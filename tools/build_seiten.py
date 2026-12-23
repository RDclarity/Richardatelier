#!/usr/bin/env python3
"""
Richard Atelier — Generator für den Bereich „Das Gesamtkonzept“ (DE, EN, IT, ES).

Liest content/seiten/sections.json (Struktur, Bereichsnamen und URL-Pfade je Sprache) und
content/seiten/<lang>/*.md (Texte) und erzeugt je Sprache:
  /gesamtkonzept/  ·  /en/whole-home-concept/  ·  /it/progetto-completo/  ·  /es/proyecto-integral/
  …/<bereich>/  und  …/<bereich>/<seite>/
sowie Sitemap-Einträge mit hreflang, einen llms.txt-Abschnitt (DE) und den Menüpunkt auf allen Seiten.

Dateinamen der Texte (in jeder Sprache gleich): _hub.md  und  <bereich-key>--<de-slug>.md
Frontmatter: title, description, lede, hero, hero_alt, magazin, leistung, cta
             Übersetzungen zusätzlich: slug (lokaler URL-Slug), nav (kurzer Navigationstitel)
Links in den Texten zeigen immer auf deutsche Pfade (/gesamtkonzept/…, /magazin/…, /einbaukuechen/ …);
der Generator setzt sie je Sprache auf die passende Seite um.

Aufruf:  python3 tools/build_seiten.py           (alles bauen)
         python3 tools/build_seiten.py --check   (nur prüfen)
         python3 tools/build_seiten.py --hub     (nur die Hub-Seiten bauen)
"""
import json, os, re, sys, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_magazin as bm

bm.CHECK_ONLY = "--check" in sys.argv
ROOT, SITE, LANGS, HOME = bm.ROOT, bm.SITE, bm.LANGS, bm.HOME
esc, inline = bm.esc, bm.inline
CONTENT = os.path.join(ROOT, "content", "seiten")
TODAY = datetime.date.today().isoformat()
DEFAULT_HERO = "homepage-hero.jpg"

MENU_LABEL = {"de": "Gesamtkonzept", "en": "Concept", "it": "Progetto", "es": "Proyecto"}
REF_LINK = {"de": ("referenzen", "Referenzen"), "en": ("references", "References"), "it": ("riferimenti", "Riferimenti"), "es": ("referencias", "Referencias")}

L = {
 "de": dict(concept="Gesamtkonzept", by="Von", hcld="Human-Centered Living Design", tradition="Wiener Tischlertradition seit 1935",
            faq="Häufige Fragen", toc="Inhalt", service="Die passende Leistung:", more="Mehr aus", connected="Wie alles zusammenhängt",
            prev="Vorheriges Thema", next="Nächstes Thema", overview="Übersicht", back_to="Zurück zum", back="Zurück zum Gesamtkonzept",
            topics="Themen", all_topics="Alle {n} Themen →", next_h="Wie es weitergeht",
            next_p="Am Anfang steht ein Gespräch, keine Präsentation. Sie erzählen, wie Sie leben möchten. Richard hört zu und sagt Ihnen ehrlich, was möglich ist.",
            areas="Bereiche des Gesamtkonzepts", mag="Magazin", area=["Wien", "Niederösterreich", "New York"]),
 "en": dict(concept="Whole-Home Concept", by="By", hcld="Human-Centered Living Design", tradition="Viennese joinery tradition since 1935",
            faq="Frequently asked questions", toc="Contents", service="The related service:", more="More from", connected="How it all connects",
            prev="Previous topic", next="Next topic", overview="Overview", back_to="Back to the", back="Back to the Whole-Home Concept",
            topics="topics", all_topics="All {n} topics →", next_h="What happens next",
            next_p="It starts with a conversation, not a presentation. You tell us how you want to live. Richard listens and tells you honestly what is possible.",
            areas="Areas of the whole-home concept", mag="Journal", area=["Vienna", "Lower Austria", "New York"]),
 "it": dict(concept="Progetto completo", by="Di", hcld="Human-Centered Living Design", tradition="Tradizione di falegnameria viennese dal 1935",
            faq="Domande frequenti", toc="Indice", service="Il servizio correlato:", more="Altro da", connected="Come tutto si collega",
            prev="Tema precedente", next="Tema successivo", overview="Panoramica", back_to="Torna al", back="Torna al progetto completo",
            topics="temi", all_topics="Tutti i {n} temi →", next_h="Come si prosegue",
            next_p="All'inizio c'è una conversazione, non una presentazione. Lei ci racconta come desidera vivere. Richard ascolta e Le dice con sincerità che cosa è possibile.",
            areas="Aree del progetto completo", mag="Rivista", area=["Vienna", "Bassa Austria", "New York"]),
 "es": dict(concept="Proyecto integral", by="Por", hcld="Human-Centered Living Design", tradition="Tradición ebanista vienesa desde 1935",
            faq="Preguntas frecuentes", toc="Contenido", service="El servicio relacionado:", more="Más de", connected="Cómo se conecta todo",
            prev="Tema anterior", next="Tema siguiente", overview="Resumen", back_to="Volver al", back="Volver al proyecto integral",
            topics="temas", all_topics="Los {n} temas →", next_h="Cómo seguimos",
            next_p="Al principio hay una conversación, no una presentación. Usted nos cuenta cómo quiere vivir. Richard escucha y le dice con honestidad qué es posible.",
            areas="Áreas del proyecto integral", mag="Revista", area=["Viena", "Baja Austria", "Nueva York"]),
}
LEISTUNG_TITLE = {
 "/einbaukuechen/": {"de": "Einbauküchen", "en": "Fitted kitchens", "it": "Cucine su misura", "es": "Cocinas a medida"},
 "/badrenovierung/": {"de": "Badrenovierung", "en": "Bathroom renovation", "it": "Ristrutturazione bagno", "es": "Reforma de baño"},
 "/einbauschraenke/": {"de": "Einbauschränke & Ankleiden", "en": "Fitted wardrobes", "it": "Armadi su misura", "es": "Armarios a medida"},
 "/gastronomie/": {"de": "Gewerbliche Räume", "en": "Commercial spaces", "it": "Spazi commerciali", "es": "Espacios comerciales"},
 "/referenzen/": {"de": "Referenzen", "en": "References", "it": "Riferimenti", "es": "Referencias"},
 "/team/": {"de": "Richard — der Kurator", "en": "Richard, the curator", "it": "Richard, il curatore", "es": "Richard, el curador"},
 "/termin/": {"de": "Erstgespräch buchen", "en": "Book a consultation", "it": "Prenota una consulenza", "es": "Reservar una consulta"},
}

# ------------------------------------------------------------------ Struktur

CFG = json.load(open(os.path.join(CONTENT, "sections.json"), encoding="utf-8"))

def base_url(lang):
    return f"{HOME[lang]}{CFG['base'][lang]}/"

def sx(sec, lang, field):
    return sec[field] if lang == "de" else sec["i18n"][lang][field]

def sec_url(sec, lang):
    return f"{base_url(lang)}{sx(sec, lang, 'path')}/"

def load():
    pages = {l: {} for l in LANGS}   # pages[lang][key]
    hubs, problems = {}, []
    for lang in LANGS:
        d = os.path.join(CONTENT, lang)
        hp = os.path.join(d, "_hub.md")
        if os.path.exists(hp):
            hubs[lang] = bm.parse_frontmatter(bm.read(hp), hp)
        for sec in CFG["sections"]:
            for slug, nav, brief in sec["pages"]:
                key = f"{sec['key']}--{slug}"
                p = os.path.join(d, key + ".md")
                if not os.path.exists(p):
                    if lang == "de":
                        problems.append(f"fehlt: content/seiten/de/{key}.md")
                    continue
                try:
                    meta, body = bm.parse_frontmatter(bm.read(p), p)
                except ValueError as e:
                    problems.append(str(e)); continue
                local = slug if lang == "de" else (meta.get("slug") or slug)
                pages[lang][key] = dict(key=key, sec=sec, slug=slug, lang=lang, meta=meta, body=body,
                                        nav=(meta.get("nav") if lang != "de" else None) or nav,
                                        brief=brief, url=f"{sec_url(sec, lang)}{local}/", file=p)
    return pages, hubs, problems

MAG_ARTS = bm.load_articles()[3]

def mag_link(lang, slug):
    return bm.art_url(MAG_ARTS, lang, slug)

def mag_title(lang, slug):
    a = MAG_ARTS[lang].get(slug) or MAG_ARTS["de"].get(slug)
    return a["meta"].get("title", slug) if a else slug

def make_linkmap(lang, pages):
    de_to = {}
    for key, e in pages["de"].items():
        de_to[e["url"]] = (pages[lang].get(key) or e)["url"]
    de_to[base_url("de")] = base_url(lang) if lang in HUBS else base_url("de")
    for sec in CFG["sections"]:
        de_to[sec_url(sec, "de")] = sec_url(sec, lang) if lang in HUBS else sec_url(sec, "de")
    def lm(url):
        path, _, frag = url.partition("#")
        frag = "#" + frag if frag else ""
        p = path if path.endswith("/") or not path.startswith("/") else path + "/"
        if p in de_to:
            return de_to[p] + frag
        m = re.match(r"^/magazin/([a-z0-9\-]+)/$", p)
        if m and m.group(1) in MAG_ARTS["de"]:
            return mag_link(lang, m.group(1)) + frag
        if p in bm.SERVICE:
            return bm.SERVICE[p][lang] + frag
        return url
    return lm

# ------------------------------------------------------------------ Bausteine

def head(lang, title, desc, url, image, alternates, ld):
    h = bm.head_block(lang, title, desc, url, image, alternates, ld)
    return re.sub(r'\n  <link rel="alternate" type="application/rss\+xml"[^>]*>', "", h)

def hero_of(e):
    hero = e["meta"].get("hero") or e["sec"].get("hero") or DEFAULT_HERO
    if not os.path.exists(os.path.join(ROOT, "assets", "img", hero)):
        hero = e["sec"].get("hero") or DEFAULT_HERO
    return hero

def card(e):
    return f"""<a class="mag-card" href="{e['url']}">
  <img src="/assets/img/{hero_of(e)}" alt="" loading="lazy" width="800" height="500">
  <div class="mag-card-body">
    <span class="mag-card-cat">{esc(sx(e['sec'], e['lang'], 'name'))}</span>
    <h3>{esc(e['nav'])}</h3>
    <p>{esc(e['meta'].get('description') or e['brief'])}</p>
  </div>
</a>"""

def section_card(sec, lang, n):
    return f"""<a class="mag-card" href="{sec_url(sec, lang)}">
  <img src="/assets/img/{sec.get('hero') or DEFAULT_HERO}" alt="" loading="lazy" width="800" height="500">
  <div class="mag-card-body">
    <span class="mag-card-cat">{n} {esc(L[lang]['topics'])}</span>
    <h3>{esc(sx(sec, lang, 'name'))}</h3>
    <p>{esc(sx(sec, lang, 'intro'))}</p>
  </div>
</a>"""

def crumbs(lang, items):
    parts = [f'<a href="{HOME[lang]}">{esc(bm.T[lang]["crumbs_home"])}</a>']
    for u, label in items:
        parts.append('<span aria-hidden="true">/</span>')
        parts.append(f'<a href="{u}">{esc(label)}</a>' if u else f"<span>{esc(label)}</span>")
    return f'<nav class="mag-crumbs" aria-label="Breadcrumb">{"".join(parts)}</nav>'

def crumbs_ld(lang, items):
    lst = [{"@type": "ListItem", "position": 1, "name": "Richard Atelier", "item": f"{SITE}{HOME[lang]}"}]
    for i, (u, label) in enumerate(items, start=2):
        lst.append({"@type": "ListItem", "position": i, "name": label, "item": f"{SITE}{u}"})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": lst}

def section_nav(lang, current=None):
    links = []
    for s in CFG["sections"]:
        cur = ' aria-current="page"' if current and s["key"] == current["key"] else ""
        links.append(f'<a href="{sec_url(s, lang)}"{cur}>{esc(sx(s, lang, "name"))}</a>')
    return f'<nav class="mag-cats" aria-label="{esc(L[lang]["areas"])}">{"".join(links)}</nav>'

PROVIDER = {"@type": "ProfessionalService", "name": "Richard Atelier", "url": SITE, "telephone": "+43-660-3607188",
            "address": {"@type": "PostalAddress", "streetAddress": "Royerstraße 7", "postalCode": "2482", "addressLocality": "Münchendorf", "addressCountry": "AT"},
            "founder": {"@type": "Person", "name": "Richard Dobrohruschka", "url": f"{SITE}/team/"}}

def render_body(lang, md, lm):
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
                h.append(f'<h{lvl} id="{a}">{inline(b[2], lm)}</h{lvl}>')
            elif b[0] == "p":
                h.append(f"<p>{inline(b[1], lm)}</p>")
            elif b[0] in ("ul", "ol"):
                h.append(f"<{b[0]}>" + "".join(f"<li>{inline(i, lm)}</li>" for i in b[1]) + f"</{b[0]}>")
            elif b[0] == "quote":
                h.append("<blockquote>" + "".join(f"<p>{inline(p.replace(chr(10), ' '), lm)}</p>" for p in b[1].split("\n\n") if p.strip()) + "</blockquote>")
            elif b[0] == "table":
                h.append(bm.render_table(b[1], lm))
            elif b[0] == "hr":
                h.append("<hr>")
        return "\n".join(h)

    intro = rb(secs[0]["blocks"]) if secs[0]["h"] is None else ""
    rest = secs[1:] if secs[0]["h"] is None else secs
    faq, body, toc = [], [], []
    faq_heads = bm.T[lang]["faq_heads"] + bm.T["de"]["faq_heads"]
    for s in rest:
        if any(s["h"].lower().startswith(x.lower()) for x in faq_heads):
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
        body.append(f'<h2 id="{a}">{inline(s["h"], lm)}</h2>\n' + rb(s["blocks"]))
    return intro, body, faq, toc

def faq_block(lang, faq, lm):
    if not faq:
        return "", None
    items = "".join(f'<details><summary>{inline(q, lm)}</summary><p class="answer">{inline(" ".join(a), lm)}</p></details>' for q, a in faq)
    html_ = f'<section class="mag-faq"><h2 id="faq">{esc(L[lang]["faq"])}</h2><div class="lp-faq">{items}</div></section>'
    clean = lambda s: re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", re.sub(r"[*_`]", "", s))
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": clean(q), "acceptedAnswer": {"@type": "Answer", "text": clean(" ".join(a))}} for q, a in faq]}
    return html_, ld

def wrap(lang, title, desc, url, hero, alternates, ld, main_html):
    alt = dict(alternates)
    lang_links = {l: ((alt[l], False) if l in alt else (HOME[l], True)) for l in LANGS}
    h = head(lang, title, desc, url, hero, alternates, ld)
    h += bm.chrome_top(lang, lang_links, current_menu=base_url(lang))
    h += main_html
    h += bm.chrome_bottom(lang)
    return h

def next_step(lang):
    t = bm.T[lang]
    return f'<section class="mag-next-step"><h2>{esc(L[lang]["next_h"])}</h2><p>{esc(L[lang]["next_p"])}</p><div class="mag-cta-actions">{bm.cta_actions(lang)}<a class="mag-btn mag-btn--ghost" href="#anfrage">{esc(t["cta_secondary"])}</a></div></section>'

# ------------------------------------------------------------------ Seiten

def page_alternates(key, pages):
    return [(l, pages[l][key]["url"]) for l in LANGS if key in pages[l] and l in HUBS]

def build_page(e, pages):
    lang, m, sec, Lx = e["lang"], e["meta"], e["sec"], L[e["lang"]]
    lm = make_linkmap(lang, pages)
    title = m.get("title") or e["nav"]
    desc = m.get("description") or e["brief"]
    hero = hero_of(e)
    w, h = bm.img_dims(hero)
    intro, body, faq, toc = render_body(lang, e["body"], lm)
    faq_html, faq_ld = faq_block(lang, faq, lm)
    cta = m.get("cta") or ("gewerbe" if sec["key"] == "gewerbe" else "gesamtkonzept")

    mag_items = [(mag_link(lang, s), mag_title(lang, s), Lx["mag"]) for s in [x.strip() for x in (m.get("magazin") or "").split(",") if x.strip()] if s in MAG_ARTS["de"]]
    parts = []
    for i, b in enumerate(body):
        parts.append(b)
        if i == 1:
            parts.append(bm.cta_box(lang, cta))
        if i == 3 and mag_items:
            parts.append(bm.read_box(lang, mag_items[:3]))
    if len(body) <= 3 and mag_items:
        parts.append(bm.read_box(lang, mag_items[:3]))

    toc_html = ""
    if len(toc) >= 3:
        toc_html = f'<details class="mag-toc" open><summary>{esc(Lx["toc"])}</summary><ol>' + "".join(f'<li><a href="#{a}">{inline(tt, lm)}</a></li>' for a, tt in toc) + "</ol></details>"

    leistung = m.get("leistung", "").strip()
    leistung_html = ""
    if leistung:
        lt = LEISTUNG_TITLE.get(leistung, {}).get(lang, leistung)
        leistung_html = f'<p class="mag-form-alt" style="margin-top:1.5rem"><span>{esc(Lx["service"])}</span><a href="{esc(lm(leistung))}">{esc(lt)} →</a></p>'

    P = pages[lang]
    in_sec = [P[f"{sec['key']}--{s}"] for s, _, _ in sec["pages"] if f"{sec['key']}--{s}" in P]
    siblings = [x for x in in_sec if x is not e]
    idx = [s for s, _, _ in sec["pages"]].index(e["slug"])
    cross = []
    for other in CFG["sections"]:
        if other["key"] == sec["key"]:
            continue
        k = f"{other['key']}--{other['pages'][idx % len(other['pages'])][0]}"
        if k in P:
            cross.append(P[k])
    i = in_sec.index(e)
    prev_e = in_sec[i - 1] if i > 0 else None
    next_e = in_sec[i + 1] if i + 1 < len(in_sec) else None
    sname = sx(sec, lang, "name")
    pn = '<nav class="mag-prevnext" aria-label="Navigation">'
    pn += f'<a class="prev" href="{prev_e["url"]}"><span>{esc(Lx["prev"])}</span><strong>{esc(prev_e["nav"])}</strong></a>' if prev_e else f'<a class="prev" href="{sec_url(sec, lang)}"><span>{esc(Lx["overview"])}</span><strong>{esc(sname)}</strong></a>'
    pn += f'<a class="next" href="{next_e["url"]}"><span>{esc(Lx["next"])}</span><strong>{esc(next_e["nav"])}</strong></a>' if next_e else f'<a class="next" href="{base_url(lang)}"><span>{esc(Lx["back_to"])}</span><strong>{esc(Lx["concept"])}</strong></a>'
    pn += "</nav>"

    cr = [(base_url(lang), Lx["concept"]), (sec_url(sec, lang), sname)]
    alternates = page_alternates(e["key"], pages)
    ld = [{"@context": "https://schema.org", "@type": "WebPage", "name": title, "description": desc, "url": f"{SITE}{e['url']}", "inLanguage": lang,
           "isPartOf": {"@type": "WebSite", "name": "Richard Atelier", "url": SITE},
           "about": {"@type": "Service", "name": f"{e['nav']} — {Lx['concept']}", "serviceType": "Interior Design", "provider": PROVIDER, "areaServed": Lx["area"]},
           "author": {"@type": "Person", "name": "Richard Dobrohruschka", "url": f"{SITE}{bm.SERVICE['/team/'][lang]}"}},
          crumbs_ld(lang, cr + [(e["url"], e["nav"])])]
    if faq_ld:
        ld.append(faq_ld)

    main = f"""
  <main class="mag-main">
    <article>
      <header class="mag-hero">
        {crumbs(lang, cr)}
        <p class="eyebrow">{esc(Lx['concept'])} · {esc(sname)}</p>
        <h1>{inline(title, lm)}</h1>
        <p class="mag-meta"><span>{esc(Lx['by'])} <a href="{bm.SERVICE['/team/'][lang]}">Richard Dobrohruschka</a></span><span>{esc(Lx['hcld'])}</span></p>
        <div class="mag-cta-top">{bm.cta_actions(lang)}</div>
        <figure class="mag-hero-img"><img src="/assets/img/{hero}" alt="{esc(m.get('hero_alt') or e['nav'])}" width="{w or 1600}" height="{h or 1000}" fetchpriority="high" decoding="async"></figure>
      </header>
      {f'<div class="mag-summary">{inline(m["lede"], lm)}</div>' if m.get("lede") else ""}
      {intro}
      {toc_html}
      <div class="mag-body">
        {chr(10).join(parts)}
        {leistung_html}
      </div>
      {faq_html}
      {next_step(lang)}
    </article>

    {bm.form_block(lang, "gewerbe" if sec["key"] == "gewerbe" else "gesamtkonzept")}

    <h2 class="mag-section-title">{esc(Lx['more'])} „{esc(sname)}“</h2>
    {section_nav(lang, sec)}
    <div class="mag-grid">{"".join(card(s) for s in siblings[:6])}</div>
    <h2 class="mag-section-title">{esc(Lx['connected'])}</h2>
    <div class="mag-grid">{"".join(card(c) for c in cross[:6])}</div>
    {pn}
    <p style="margin-top:2rem"><a class="static-cta" href="{base_url(lang)}">{esc(Lx['back'])}</a></p>
  </main>
"""
    return wrap(lang, f"{title} — Richard Atelier", desc, e["url"], hero, alternates, ld, main)

def build_section(sec, lang, pages):
    Lx = L[lang]
    url = sec_url(sec, lang)
    items = [pages[lang][f"{sec['key']}--{s}"] for s, _, _ in sec["pages"] if f"{sec['key']}--{s}" in pages[lang]]
    name, intro = sx(sec, lang, "name"), sx(sec, lang, "intro")
    title = f"{name} — {Lx['concept']} — Richard Atelier"
    alternates = [(l, sec_url(sec, l)) for l in LANGS if l in HUBS]
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": name, "url": f"{SITE}{url}", "description": intro, "inLanguage": lang,
           "hasPart": [{"@type": "WebPage", "name": i["nav"], "url": f"{SITE}{i['url']}"} for i in items]},
          crumbs_ld(lang, [(base_url(lang), Lx["concept"]), (url, name)])]
    main = f"""
  <main class="mag-main mag-main--wide">
    <header class="mag-index-hero">
      {crumbs(lang, [(base_url(lang), Lx["concept"]), (None, name)])}
      <h1>{sx(sec, lang, 'h1')}</h1>
      <p>{esc(intro)}</p>
      <div class="mag-cta-top" style="margin-top:1.4rem">{bm.cta_actions(lang)}</div>
      {section_nav(lang, sec)}
    </header>
    <div class="mag-grid">{"".join(card(i) for i in items)}</div>
    {bm.form_block(lang, "gewerbe" if sec["key"] == "gewerbe" else "gesamtkonzept")}
    <p style="margin-top:2rem"><a class="static-cta" href="{base_url(lang)}">{esc(Lx['back'])}</a></p>
  </main>
"""
    return url, wrap(lang, title, intro[:158], url, sec.get("hero") or DEFAULT_HERO, alternates, ld, main)

DECK_V = "202612232"

def build_hub_deck(lang, deck_html):
    """Hub als Foliendeck im Stil der Startseite: Inhalt liegt fertig in content/seiten/<lang>/_hub.html."""
    meta, Lx, url = HUBS[lang][0], L[lang], base_url(lang)
    desc = meta.get("description", "")
    alternates = [(l, base_url(l)) for l in LANGS if l in HUBS]
    ld = [{"@context": "https://schema.org", "@type": "Service", "name": f"{Lx['concept']} — Human-Centered Living Design", "serviceType": "Interior Design",
           "description": desc, "url": f"{SITE}{url}", "provider": PROVIDER, "areaServed": Lx["area"]},
          crumbs_ld(lang, [(url, Lx["concept"])])]
    page = wrap(lang, f"{meta.get('title', Lx['concept'])} — Richard Atelier", desc, url, meta.get("hero") or DEFAULT_HERO, alternates, ld, "@@DECK@@")
    page = page[:page.index("@@DECK@@")] + "\n" + deck_html + f"""
  <script src="/assets/script.js?v=202609253"></script>
  <script>
  /* Schnellkontakt-Leiste (Handy): ausblenden, solange Hero oder Kontaktformular sichtbar sind */
  (function () {{
    var bar = document.querySelector(".gk-sticky"), deck = document.querySelector(".deck");
    if (!bar || !deck || !("IntersectionObserver" in window)) return;
    var seen = {{}};
    var io = new IntersectionObserver(function (es) {{
      es.forEach(function (e) {{ seen[e.target.id || "hero"] = e.isIntersecting; }});
      bar.classList.toggle("is-on", !seen.hero && !seen.kontakt);
    }}, {{ root: deck, threshold: 0.15 }});
    io.observe(document.querySelector(".gk-hero")); io.observe(document.getElementById("kontakt"));
  }})();
  </script>
</body>
</html>
"""
    page = re.sub(r'/assets/magazin\.css\?v=\d+', f"/assets/gesamtkonzept.css?v={DECK_V}", page)
    page = page.replace('<body data-theme="light" class="static-page magazin has-sticky-cta">', '<body data-theme="dark">')
    if lang != "de":   # oben rechts: gleiche Beschriftung wie der Haupt-Button, Ziel ist das Formular auf der Seite
        label = re.search(r'<a class="cta-button" href="#kontakt">([^<]+)</a>', deck_html)
        page = re.sub(r'<a class="ui-termin" href="#anfrage">[^<]*</a>',
                      f'<a class="ui-termin" href="#kontakt">{label.group(1) if label else Lx["concept"]}</a>', page)
    return url, page.replace('  <div class="mag-progress" aria-hidden="true"></div>\n', "")

def build_hub(lang, pages):
    deck = os.path.join(CONTENT, lang, "_hub.html")
    if os.path.exists(deck):
        return build_hub_deck(lang, bm.read(deck))
    meta, body = HUBS[lang]
    Lx = L[lang]
    lm = make_linkmap(lang, pages)
    url = base_url(lang)
    title = meta.get("title", Lx["concept"])
    desc = meta.get("description", "")
    hero = meta.get("hero") or DEFAULT_HERO
    w, h = bm.img_dims(hero)
    intro, secs, faq, toc = render_body(lang, body, lm)
    faq_html, faq_ld = faq_block(lang, faq, lm)
    parts = []
    for i, b in enumerate(secs):
        parts.append(b)
        if i == 1:
            parts.append(bm.cta_box(lang, "gesamtkonzept"))
    overview = ""
    for sec in CFG["sections"]:
        items = [pages[lang][f"{sec['key']}--{s}"] for s, _, _ in sec["pages"] if f"{sec['key']}--{s}" in pages[lang]]
        overview += (f'<h2 class="mag-section-title" id="{sx(sec, lang, "path")}">{esc(sx(sec, lang, "name"))}</h2>'
                     f'<p class="mag-cat-intro">{esc(sx(sec, lang, "intro"))} <a href="{sec_url(sec, lang)}">{esc(Lx["all_topics"].format(n=len(items)))}</a></p>'
                     f'<div class="mag-grid">' + "".join(card(i) for i in items) + "</div>")
    alternates = [(l, base_url(l)) for l in LANGS if l in HUBS]
    ld = [{"@context": "https://schema.org", "@type": "Service", "name": f"{Lx['concept']} — Human-Centered Living Design", "serviceType": "Interior Design",
           "description": desc, "url": f"{SITE}{url}", "provider": PROVIDER, "areaServed": Lx["area"]},
          crumbs_ld(lang, [(url, Lx["concept"])])]
    if faq_ld:
        ld.append(faq_ld)
    main = f"""
  <main class="mag-main mag-main--wide">
    <article>
      <header class="mag-hero">
        {crumbs(lang, [(None, Lx["concept"])])}
        <p class="eyebrow">{esc(meta.get('eyebrow', Lx['hcld']))}</p>
        <h1>{inline(title, lm)}</h1>
        <p class="mag-meta"><span>{esc(Lx['by'])} <a href="{bm.SERVICE['/team/'][lang]}">Richard Dobrohruschka</a></span><span>{esc(Lx['tradition'])}</span></p>
        <div class="mag-cta-top">{bm.cta_actions(lang)}</div>
        {section_nav(lang)}
        <figure class="mag-hero-img"><img src="/assets/img/{hero}" alt="{esc(meta.get('hero_alt', title))}" width="{w or 1600}" height="{h or 1000}" fetchpriority="high" decoding="async"></figure>
      </header>
      {f'<div class="mag-summary">{inline(meta["lede"], lm)}</div>' if meta.get("lede") else ""}
      {intro}
      <div class="mag-body">
        {chr(10).join(parts)}
      </div>
    </article>
    <div class="mag-grid">{"".join(section_card(s, lang, len(s["pages"])) for s in CFG["sections"])}</div>
    {overview}
    {faq_html}
    {bm.form_block(lang, "gesamtkonzept")}
  </main>
"""
    return url, wrap(lang, f"{title} — Richard Atelier", desc, url, hero, alternates, ld, main)

# ------------------------------------------------------------------ Sitemap, llms.txt, Menüs

def update_sitemap(entries):
    p = os.path.join(ROOT, "sitemap.xml")
    sm = bm.read(p)
    bases = [f"<loc>{SITE}{base_url(l)}" for l in LANGS]
    blocks = re.findall(r"\s*<url>.*?</url>", sm, re.S)
    keep = [b for b in blocks if not any(x in b for x in bases)]
    new = []
    for u, alts in entries:
        x = f"\n  <url>\n    <loc>{SITE}{u}</loc>\n    <lastmod>{TODAY}</lastmod>"
        for l, au in alts:
            x += f'\n    <xhtml:link rel="alternate" hreflang="{l}" href="{SITE}{au}"/>'
        if alts:
            xd = dict(alts).get("en") or dict(alts).get("de")
            x += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{xd}"/>'
        new.append(x + "\n  </url>")
    headpart = re.sub(r"\s*$", "", sm[:sm.index("<url>")])
    bm.write(p, headpart + "".join(keep) + "".join(new) + "\n</urlset>\n")
    return len(keep), len(new)

def update_llms(pages):
    p = os.path.join(ROOT, "llms.txt")
    text = bm.read(p)
    if not text.startswith("# Richard Atelier"):
        print("WARNUNG: llms.txt sieht beschädigt aus, wird nicht verändert."); return
    start, end = "<!-- gesamtkonzept:start -->", "<!-- gesamtkonzept:end -->"
    other = ", ".join(f"[{L[l]['concept']}]({SITE}{base_url(l)})" for l in LANGS if l != "de" and l in HUBS)
    lines = [start, "", "## Das Gesamtkonzept (Philosophie und Leistungsbereich)", "",
             f"[Das Gesamtkonzept]({SITE}{base_url('de')}): {HUBS['de'][0].get('description', '') if 'de' in HUBS else ''}"
             + (f" Auch auf Englisch, Italienisch und Spanisch: {other}." if other else ""), ""]
    for sec in CFG["sections"]:
        lines.append(f"### {sec['name']}")
        lines.append(f"[Übersicht {sec['name']}]({SITE}{sec_url(sec, 'de')}): {sec['intro']}")
        for slug, _, _ in sec["pages"]:
            e = pages["de"].get(f"{sec['key']}--{slug}")
            if e:
                lines.append(f"- [{e['meta'].get('title', e['nav'])}]({SITE}{e['url']}): {e['meta'].get('description', '')}")
        lines.append("")
    lines.append(end)
    block = "\n".join(lines)
    if start in text and end in text:
        text = text[:text.index(start)] + block + text[text.index(end) + len(end):]
    elif "<!-- magazin:start -->" in text:
        text = text.replace("<!-- magazin:start -->", block + "\n\n<!-- magazin:start -->", 1)
    else:
        text = text.rstrip() + "\n\n" + block + "\n"
    bm.write(p, text)

def update_menus(langs):
    """Menüpunkt vor „Referenzen/References/…“ auf allen Seiten der Sprachen in langs (idempotent)."""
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
            if not m or m.group(1) not in langs:
                continue
            lang = m.group(1)
            seg, label = CFG["base"][lang], MENU_LABEL[lang]
            ref_seg, ref_label = REF_LINK[lang]
            pre = r'(?:\.\./)*|/(?:en/|it/|es/)?'
            if re.search(rf'href="(?:{pre}){re.escape(seg)}/"(?: aria-current="page")?>{re.escape(label)}</a>', s):
                continue
            rm = re.search(rf'<a href="({pre}){ref_seg}/"( aria-current="page")?>{ref_label}</a>', s)
            if not rm:
                continue
            new = s.replace(rm.group(0), f'<a href="{rm.group(1)}{seg}/">{label}</a>\n    {rm.group(0)}', 1)
            if new != s:
                bm.write(p, new); changed += 1
    return changed

# ------------------------------------------------------------------ Main

PAGES, HUBS, PROBLEMS = load()

def main():
    pages = PAGES
    if "--hub" in sys.argv:   # nur die Hub-Seiten, ohne Sitemap/Unterseiten
        for lang in HUBS:
            u, h = build_hub(lang, pages)
            bm.write(os.path.join(ROOT, u.strip("/"), "index.html"), h)
        print("Hub-Seiten gebaut"); return
    for lang in LANGS:
        n = len(pages[lang])
        if n or lang in HUBS:
            print(f"{lang}: {n} Seiten mit Text" + ("" if lang in HUBS else " (ohne _hub.md, Sprache wird nicht gebaut)"))
    valid = {base_url("de")} | {sec_url(s, "de") for s in CFG["sections"]} | {x["url"] for x in pages["de"].values()}
    problems = list(PROBLEMS)
    for lang in LANGS:
        for e in pages[lang].values():
            words = len(re.findall(r"\w+", e["body"]))
            if words < (500 if lang == "de" else 450):
                problems.append(f"{lang}/{e['key']}: nur {words} Wörter")
            for s in [x.strip() for x in (e["meta"].get("magazin") or "").split(",") if x.strip()]:
                if s not in MAG_ARTS["de"]:
                    problems.append(f"{lang}/{e['key']}: Magazin-Slug unbekannt: {s}")
            for u in re.findall(r"\]\((/[^)\s#]*)", e["body"]):
                uu = u if u.endswith("/") else u + "/"
                ok = uu in valid or os.path.exists(os.path.join(ROOT, u.strip("/"), "index.html"))
                if not ok or (lang != "de" and uu.startswith(("/en/", "/it/", "/es/"))):
                    problems.append(f"{lang}/{e['key']}: Link-Ziel bitte als deutschen Pfad angeben: {u}")
        if lang != "de":
            urls = [e["url"] for e in pages[lang].values()]
            if len(urls) != len(set(urls)):
                problems.append(f"{lang}: doppelte URLs")
    if problems:
        print("Hinweise:"); [print("  -", x) for x in problems]

    entries, written = [], 0
    for lang in LANGS:
        if lang not in HUBS:
            continue
        for e in pages[lang].values():
            bm.write(os.path.join(ROOT, e["url"].strip("/"), "index.html"), build_page(e, pages))
            entries.append((e["url"], page_alternates(e["key"], pages))); written += 1
        for sec in CFG["sections"]:
            u, h = build_section(sec, lang, pages)
            bm.write(os.path.join(ROOT, u.strip("/"), "index.html"), h)
            entries.append((u, [(l, sec_url(sec, l)) for l in LANGS if l in HUBS])); written += 1
        u, h = build_hub(lang, pages)
        bm.write(os.path.join(ROOT, u.strip("/"), "index.html"), h)
        entries.append((u, [(l, base_url(l)) for l in LANGS if l in HUBS])); written += 1
    kept, new = update_sitemap(entries)
    update_llms(pages)
    menus = update_menus([l for l in LANGS if l in HUBS])
    print(f"Geschrieben: {written} Seiten, Sitemap: {kept} bestehende + {new} Konzept-URLs, Menüs ergänzt: {menus}" + (" (CHECK-Modus)" if bm.CHECK_ONLY else ""))

if __name__ == "__main__":
    main()
