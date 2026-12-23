#!/usr/bin/env python3
"""
Erzeugt content/seiten/<lang>/_hub.html (Gesamtkonzept-Hub als Foliendeck im Stil der
Startseite) für DE, EN, IT, ES aus EINER Vorlage. Texte stehen unten in T.
Danach bauen:  python3 tools/build_seiten.py --hub

Aufruf:  python3 tools/hub_deck.py
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(ROOT, "content", "seiten", "sections.json"), encoding="utf-8"))
PHONE, PHONE_HREF, WA = "+43 660 3607188", "tel:+436603607188", "https://wa.me/436603607188"
ENDPOINT = "https://nbnpeoiqiakwnnkorxim.supabase.co/functions/v1/richard-atelier-contact-mail"

# Bilder bleiben in allen Sprachen gleich
HERO = ("new-york-showroom.jpg", 1600, 902)
ROWS = ["raumplanung", "lichtplanung", "materialkonzept", "tischlerei-einbauten", "moeblierung", "textilien", "kunst-und-objekte"]
ROOMS = [("wohnzimmer", "homepage-hero.jpg", "60% 80%"), ("wohnkueche", "kueche-referenz-01.jpg", "55% 50%"),
         ("private-suite", "badrenovierung-leistungen.jpg", "80% 50%"), ("private-suite", "schrank-verarbeitung.jpg", "50% 50%"),
         ("draussen-wohnen", "kueche-dekton-outdoor.jpg", "50% 60%")]
STEPS = ["erstgespraech", "zuhoeren-und-verstehen", "das-konzept", "die-planung", "die-umsetzung", "uebergabe-und-begleitung"]

T = {
 "de": dict(
  home="/", base="/gesamtkonzept/", privacy="/datenschutz/", danke="/danke/",
  primary=("Erstgespräch buchen", "/termin/"), secondary="Anfrage senden", call="Anrufen",
  dots=["Gesamtkonzept", "Die Idee", "Die Frage", "Alles aus einer Hand", "Räume", "Der Weg", "Kontakt"],
  slides_nav="Folien-Navigation",
  hero_alt="Küche, Esstisch, Wohnbereich, Bad und Schlafzimmer in einem durchgehenden, warm beleuchteten Raum",
  h1="Gesamtkonzept", claim="Ein Ansprechpartner. Ein Konzept. Ein Zuhause.",
  person=("Richard Dobrohruschka", "Tischlermeister in 3. Generation · Ihr Ansprechpartner"),
  facts=["Seit 1935", "Wien · New York", "Planung bis Übergabe"],
  idea_eyebrow="Die Idee", idea_h2="Nicht Raum für Raum. <strong>Alles als Ganzes.</strong>",
  idea_lede="Damit Küche, Bad, Möbel und Licht zusammengehören.",
  idea_alt="Küche in Nussholz mit heller Kochinsel und Holzhockern",
  q_eyebrow="Am Anfang", q="„Wie möchten Sie leben?“",
  blocks_eyebrow="Die Bausteine", blocks_h2="Alles aus <strong>einer Hand.</strong>",
  blocks_alt="Ankleide mit maßgefertigten Einbauten und integriertem Licht",
  rows=["Grundriss", "Licht", "Material", "Einbauten", "Möbel", "Textilien", "Kunst"],
  rooms_h2="Die Räume", rooms=["Wohnen", "Kochen", "Baden", "Ankleiden", "Draußen"],
  rooms_alt=["Wohnzimmer mit hohen Fenstern und großem Sofa am Abend", "Küche in Nussholz mit heller Kochinsel",
             "Bad in grauem Stein mit Waschtisch aus Holz", "Begehbare Ankleide in dunklem Holz", "Überdachte Außenküche mit langer Theke"],
  way_eyebrow="Der Weg", way_h2="Sechs Stationen. <strong>Ein Ansprechpartner.</strong>",
  steps=["Erstgespräch", "Zuhören", "Konzept", "Planung", "Umsetzung", "Übergabe"],
  way_cta="Mit Station 1 beginnen",
  more="Mehr erfahren", more_aria="Bereiche des Gesamtkonzepts",
  secs=["Philosophie", "Bausteine", "Räume", "Zuhause", "Lebensphasen", "Gewerblich", "Ablauf"],
  c_eyebrow="Der erste Strich", c_person="Ich melde mich persönlich bei Ihnen.",
  c_note="In der Regel innerhalb eines Werktags.",
  c_phone="Oder rufen Sie direkt an:", c_label="Erzählen Sie uns, <strong>wie Sie leben möchten.</strong>",
  interest="Ich interessiere mich für", interest_aria="Interesse", chips=("Private Räume", "Gewerblich"),
  honeypot="Firma (bitte leer lassen)", email="Ihre E-Mail-Adresse", phone="Ihre Telefonnummer", send="Anfrage senden",
  sending="Wird gesendet …", error="Senden fehlgeschlagen. Bitte später erneut versuchen oder direkt anrufen.",
  invalid="Bitte geben Sie E-Mail und Telefonnummer korrekt ein.",
  privacy_txt="Mit dem Absenden stimmen Sie der Verarbeitung Ihrer Angaben zur Kontaktaufnahme zu.", privacy_lbl="Datenschutz",
  footer=[("/magazin/", "Magazin"), ("/lieferanten/", "Lieferanten"), ("/karriere/", "Karriere"), ("/impressum/", "Impressum"), ("/datenschutz/", "Datenschutz")],
  footer_aria="Weitere Seiten", contact_aria="Kontakt", sticky_aria="Schnellkontakt",
 ),
 "en": dict(
  home="/en/", base="/en/whole-home-concept/", privacy="/en/privacy-policy/", danke="/en/danke/",
  primary=("Send an enquiry", "#kontakt"), secondary=None, call="Call",
  dots=["Whole-home concept", "The idea", "The question", "From one source", "Rooms", "The journey", "Contact"],
  slides_nav="Slide navigation",
  hero_alt="Kitchen, dining table, living area, bathroom and bedroom in one continuous, warmly lit space",
  h1="Whole-Home Concept", claim="One point of contact. One concept. One home.",
  person=("Richard Dobrohruschka", "Third-generation master joiner · Your point of contact"),
  facts=["Since 1935", "Vienna · New York", "From plan to handover"],
  idea_eyebrow="The idea", idea_h2="Not room by room. <strong>Everything as one.</strong>",
  idea_lede="So that kitchen, bathroom, furniture and light belong together.",
  idea_alt="Walnut kitchen with a light kitchen island and wooden stools",
  q_eyebrow="Where it begins", q="“How do you want to live?”",
  blocks_eyebrow="The elements", blocks_h2="Everything from <strong>one source.</strong>",
  blocks_alt="Dressing room with made-to-measure built-ins and integrated lighting",
  rows=["Layout", "Light", "Material", "Built-ins", "Furniture", "Textiles", "Art"],
  rooms_h2="The rooms", rooms=["Living", "Cooking", "Bathing", "Dressing", "Outdoors"],
  rooms_alt=["Living room with tall windows and a large sofa in the evening", "Walnut kitchen with a light kitchen island",
             "Bathroom in grey stone with a wooden vanity", "Walk-in wardrobe in dark wood", "Covered outdoor kitchen with a long counter"],
  way_eyebrow="The journey", way_h2="Six stages. <strong>One point of contact.</strong>",
  steps=["First conversation", "Listening", "Concept", "Planning", "Build", "Handover"],
  way_cta="Start with stage 1",
  more="Read more", more_aria="Areas of the whole-home concept",
  secs=["Philosophy", "Elements", "Rooms", "Homes", "Life stages", "Commercial", "Process"],
  c_eyebrow="The first line", c_person="I will get back to you personally.",
  c_note="Usually within one working day.",
  c_phone="Or call us directly:", c_label="Tell us <strong>how you want to live.</strong>",
  interest="I'm interested in", interest_aria="Interest", chips=("Private spaces", "Commercial"),
  honeypot="Company (please leave empty)", email="Your email address", phone="Your phone number", send="Send enquiry",
  sending="Sending …", error="Sending failed. Please try again later or call us directly.",
  invalid="Please enter a valid email address and phone number.",
  privacy_txt="By sending, you agree that we process your details to contact you.", privacy_lbl="Privacy policy",
  footer=[("/en/journal/", "Journal"), ("/en/suppliers/", "Suppliers"), ("/en/careers/", "Careers"), ("/en/imprint/", "Imprint"), ("/en/privacy-policy/", "Privacy")],
  footer_aria="More pages", contact_aria="Contact", sticky_aria="Quick contact",
 ),
 "it": dict(
  home="/it/", base="/it/progetto-completo/", privacy="/it/privacy/", danke="/it/danke/",
  primary=("Invia una richiesta", "#kontakt"), secondary=None, call="Chiama",
  dots=["Progetto completo", "L'idea", "La domanda", "Da un'unica mano", "Ambienti", "Il percorso", "Contatto"],
  slides_nav="Navigazione delle slide",
  hero_alt="Cucina, tavolo da pranzo, zona giorno, bagno e camera da letto in un unico spazio continuo dalla luce calda",
  h1="Progetto completo", claim="Un solo interlocutore. Un progetto. Una casa.",
  person=("Richard Dobrohruschka", "Maestro falegname di terza generazione · Il Suo interlocutore"),
  facts=["Dal 1935", "Vienna · New York", "Dal progetto alla consegna"],
  idea_eyebrow="L'idea", idea_h2="Non stanza per stanza. <strong>Tutto come un insieme.</strong>",
  idea_lede="Perché cucina, bagno, mobili e luce stiano insieme.",
  idea_alt="Cucina in noce con isola chiara e sgabelli in legno",
  q_eyebrow="All'inizio", q="«Come desidera vivere?»",
  blocks_eyebrow="Gli elementi", blocks_h2="Tutto da <strong>un'unica mano.</strong>",
  blocks_alt="Cabina armadio con arredi su misura e luce integrata",
  rows=["Pianta", "Luce", "Materiali", "Arredi su misura", "Mobili", "Tessuti", "Arte"],
  rooms_h2="Gli ambienti", rooms=["Vivere", "Cucinare", "Bagno", "Vestirsi", "All'aperto"],
  rooms_alt=["Soggiorno con finestre alte e grande divano di sera", "Cucina in noce con isola chiara",
             "Bagno in pietra grigia con mobile lavabo in legno", "Cabina armadio in legno scuro", "Cucina esterna coperta con lungo bancone"],
  way_eyebrow="Il percorso", way_h2="Sei tappe. <strong>Un solo interlocutore.</strong>",
  steps=["Primo colloquio", "Ascolto", "Concept", "Progettazione", "Realizzazione", "Consegna"],
  way_cta="Iniziare dalla tappa 1",
  more="Approfondire", more_aria="Aree del progetto completo",
  secs=["Filosofia", "Elementi", "Ambienti", "Abitazioni", "Fasi della vita", "Spazi commerciali", "Percorso"],
  c_eyebrow="Il primo tratto", c_person="La ricontatto personalmente.",
  c_note="Di solito entro un giorno lavorativo.",
  c_phone="Oppure ci chiami direttamente:", c_label="Ci racconti <strong>come desidera vivere.</strong>",
  interest="Ambito di interesse", interest_aria="Interesse", chips=("Spazi privati", "Commerciale"),
  honeypot="Azienda (lasciare vuoto)", email="Il Suo indirizzo email", phone="Il Suo numero di telefono", send="Invia richiesta",
  sending="Invio in corso …", error="Invio non riuscito. Riprovi più tardi o ci chiami direttamente.",
  invalid="Inserisca un indirizzo email e un numero di telefono validi.",
  privacy_txt="Inviando, acconsente al trattamento dei Suoi dati per essere ricontattato.", privacy_lbl="Privacy",
  footer=[("/it/rivista/", "Rivista"), ("/it/fornitori/", "Fornitori"), ("/it/carriera/", "Carriera"), ("/it/note-legali/", "Note legali"), ("/it/privacy/", "Privacy")],
  footer_aria="Altre pagine", contact_aria="Contatto", sticky_aria="Contatto rapido",
 ),
 "es": dict(
  home="/es/", base="/es/proyecto-integral/", privacy="/es/privacidad/", danke="/es/danke/",
  primary=("Enviar una consulta", "#kontakt"), secondary=None, call="Llamar",
  dots=["Proyecto integral", "La idea", "La pregunta", "De una sola mano", "Estancias", "El camino", "Contacto"],
  slides_nav="Navegación de diapositivas",
  hero_alt="Cocina, mesa de comedor, salón, baño y dormitorio en un espacio continuo con luz cálida",
  h1="Proyecto integral", claim="Un solo interlocutor. Un concepto. Un hogar.",
  person=("Richard Dobrohruschka", "Maestro ebanista de tercera generación · Su interlocutor"),
  facts=["Desde 1935", "Viena · Nueva York", "Del plano a la entrega"],
  idea_eyebrow="La idea", idea_h2="No estancia por estancia. <strong>Todo como un conjunto.</strong>",
  idea_lede="Para que cocina, baño, muebles y luz formen un todo.",
  idea_alt="Cocina de nogal con isla clara y taburetes de madera",
  q_eyebrow="Al principio", q="«¿Cómo quiere vivir?»",
  blocks_eyebrow="Los elementos", blocks_h2="Todo de <strong>una sola mano.</strong>",
  blocks_alt="Vestidor con muebles a medida e iluminación integrada",
  rows=["Planta", "Luz", "Materiales", "Mobiliario a medida", "Muebles", "Textiles", "Arte"],
  rooms_h2="Las estancias", rooms=["Vivir", "Cocinar", "Baño", "Vestidor", "Exterior"],
  rooms_alt=["Salón con ventanales altos y un gran sofá al atardecer", "Cocina de nogal con isla clara",
             "Baño en piedra gris con mueble de lavabo de madera", "Vestidor en madera oscura", "Cocina exterior cubierta con barra larga"],
  way_eyebrow="El camino", way_h2="Seis etapas. <strong>Un solo interlocutor.</strong>",
  steps=["Primera conversación", "Escuchar", "Concepto", "Planificación", "Ejecución", "Entrega"],
  way_cta="Empezar por la etapa 1",
  more="Saber más", more_aria="Áreas del proyecto integral",
  secs=["Filosofía", "Elementos", "Estancias", "Viviendas", "Etapas de la vida", "Comercial", "Proceso"],
  c_eyebrow="El primer trazo", c_person="Le contacto personalmente.",
  c_note="Normalmente en un día laborable.",
  c_phone="O llámenos directamente:", c_label="Cuéntenos <strong>cómo quiere vivir.</strong>",
  interest="Me interesa", interest_aria="Interés", chips=("Espacios privados", "Comercial"),
  honeypot="Empresa (dejar en blanco)", email="Su correo electrónico", phone="Su número de teléfono", send="Enviar consulta",
  sending="Enviando …", error="Error al enviar. Inténtelo más tarde o llámenos directamente.",
  invalid="Introduzca un correo electrónico y un número de teléfono válidos.",
  privacy_txt="Al enviar, acepta que tratemos sus datos para contactarle.", privacy_lbl="Privacidad",
  footer=[("/es/revista/", "Revista"), ("/es/proveedores/", "Proveedores"), ("/es/carrera/", "Carrera"), ("/es/aviso-legal/", "Aviso legal"), ("/es/privacidad/", "Privacidad")],
  footer_aria="Más páginas", contact_aria="Contacto", sticky_aria="Contacto rápido",
 ),
}

def slug(lang, sec_key, de_slug):
    """Lokaler URL-Slug einer Themenseite (Frontmatter slug:, sonst deutscher Slug)."""
    if lang == "de":
        return de_slug
    p = os.path.join(ROOT, "content", "seiten", lang, f"{sec_key}--{de_slug}.md")
    m = re.search(r"^slug:\s*(.+)$", open(p, encoding="utf-8").read(), re.M)
    return m.group(1).strip() if m else de_slug

def sec_path(lang, key):
    s = next(x for x in CFG["sections"] if x["key"] == key)
    return s["path"] if lang == "de" else s["i18n"][lang]["path"]

def page(lang, key, de_slug):
    return f"{T[lang]['base']}{sec_path(lang, key)}/{slug(lang, key, de_slug)}/"

def build(lang):
    t = T[lang]
    nl = "\n"
    dots = nl.join(f'      <li data-active="{"true" if i == 0 else "false"}" style="--tip:var(--ubahn-u{c})"><button type="button" aria-label="{i + 1} — {d}">{i + 1}</button><span class="dot-tip" aria-hidden="true">{d}</span></li>'
                   for i, (d, c) in enumerate(zip(t["dots"], [1, 2, 3, 4, 5, 6, 1])))
    prim_label, prim_href = t["primary"]
    second = f'\n          <a class="hero-cta-secondary" href="#kontakt">{t["secondary"]}</a>' if t["secondary"] else ""
    rows = nl.join(f'          <li><a href="{page(lang, "bausteine", s)}">{n}</a></li>' for n, s in zip(t["rows"], ROWS))
    rooms = nl.join(f'      <a class="gk-room" href="{page(lang, "raeume", s)}"><img src="/assets/img/{f}" alt="{a}" style="object-position:{pos}" loading="lazy"><span>{n}</span></a>'
                    for n, a, (s, f, pos) in zip(t["rooms"], t["rooms_alt"], ROOMS))
    steps = nl.join(f'          <li style="--dot:var(--ubahn-u{i + 1})"><a href="{page(lang, "ablauf", s)}">{n}</a></li>' for i, (n, s) in enumerate(zip(t["steps"], STEPS)))
    secs = nl.join(f'          <a href="{t["base"]}{sec_path(lang, s["key"])}/">{n}</a>' for n, s in zip(t["secs"], CFG["sections"]))
    facts = "".join(f"<li>{f}</li>" for f in t["facts"])
    footer = nl.join(f'          <a href="{h}">{n}</a>' for h, n in t["footer"])
    return f'''  <div class="ui-clocks" aria-hidden="true">
    <span class="clock clock--vie">VIE <span data-clock="vie">--:--</span></span>
    <span class="clock clock--nyc">NYC <span data-clock="nyc">--:--</span></span>
  </div>

  <nav aria-label="{t["slides_nav"]}">
    <ol class="ui-dots">
{dots}
    </ol>
  </nav>

  <main class="deck">
    <div class="thread-layer" aria-hidden="true">
      <svg width="100%" height="100%" preserveAspectRatio="none"><path class="thread-path" d=""></path></svg>
    </div>

    <!-- 01 · Hero -->
    <section class="slide slide--hero slide--feature gk-hero" data-theme="dark" aria-label="{t["dots"][0]}">
      <img class="feature-media" src="/assets/img/{HERO[0]}" alt="{t["hero_alt"]}" width="{HERO[1]}" height="{HERO[2]}" fetchpriority="high"><span class="ai-disclosure">KI-GENERIERT</span>
      <div class="px-group" data-px="0.15">
        <div class="hero-mark">
          <span class="mark-line reveal-line" aria-hidden="true"></span>
          <h1 class="mark-word reveal" style="--d:200ms">{t["h1"]} <span class="mark-sub">Richard Atelier</span></h1>
        </div>
        <p class="hero-claim reveal" style="--d:400ms">{t["claim"]}</p>
        <div class="hero-actions reveal">
          <a class="cta-button" href="{prim_href}">{prim_label}</a>{second}
          <a class="hero-phone" href="{PHONE_HREF}">{PHONE}</a>
        </div>
        <div class="gk-person reveal" style="--d:600ms">
          <img src="/assets/img/richard-dobrohruschka-portrait.webp" alt="Richard Dobrohruschka" width="56" height="56">
          <span><strong>{t["person"][0]}</strong>{t["person"][1]}</span>
        </div>
        <ul class="gk-facts reveal" style="--d:750ms">{facts}</ul>
      </div>
    </section>

    <!-- 02 · Die Idee -->
    <section class="slide slide--split" data-theme="light" aria-label="{t["dots"][1]}">
      <figure class="figure" data-px="-0.09">
        <img class="reveal-img" src="/assets/img/kueche-referenz-01.jpg" alt="{t["idea_alt"]}" width="1600" height="1067" loading="lazy">
      </figure>
      <div class="split-copy" data-px="0.16">
        <p class="eyebrow reveal" style="--d:150ms">{t["idea_eyebrow"]}</p>
        <h2 class="display reveal" style="--d:300ms">{t["idea_h2"]}</h2>
        <p class="lede reveal" style="--d:550ms">{t["idea_lede"]}</p>
      </div>
    </section>

    <!-- 03 · Die Frage -->
    <section class="slide slide--question gk-question" data-theme="sand" aria-label="{t["dots"][2]}">
      <img class="slide-video" src="/assets/img/badrenovierung-detail-02.jpg" alt="" width="1350" height="1800" loading="lazy">
      <div class="px-group" data-px="0.15">
        <p class="eyebrow reveal">{t["q_eyebrow"]}</p>
        <h2 class="display reveal" style="--d:300ms"><strong>{t["q"]}</strong></h2>
      </div>
    </section>

    <!-- 04 · Alles aus einer Hand -->
    <section class="slide slide--split split--imgright" data-theme="light" aria-label="{t["dots"][3]}">
      <figure class="figure" data-px="-0.09">
        <img class="reveal-img" src="/assets/img/schrank-hero.jpg" alt="{t["blocks_alt"]}" width="1600" height="1067" loading="lazy">
      </figure>
      <div class="split-copy" data-px="0.16">
        <p class="eyebrow reveal" style="--d:150ms">{t["blocks_eyebrow"]}</p>
        <h2 class="display reveal" style="--d:300ms">{t["blocks_h2"]}</h2>
        <ul class="gk-list reveal" style="--d:550ms">
{rows}
        </ul>
      </div>
    </section>

    <!-- 05 · Räume -->
    <section class="slide gk-rooms" data-theme="dark" aria-label="{t["dots"][4]}">
      <h2 class="gk-sr">{t["rooms_h2"]}</h2>
{rooms}
    </section>

    <!-- 06 · Der Weg -->
    <section class="slide gk-way" data-theme="light" aria-label="{t["dots"][5]}">
      <div class="px-group" data-px="0.15">
        <p class="eyebrow reveal">{t["way_eyebrow"]}</p>
        <h2 class="display reveal" style="--d:200ms">{t["way_h2"]}</h2>
        <ol class="gk-line reveal" style="--d:450ms">
{steps}
        </ol>
        <a class="cta-button gk-way-cta reveal" style="--d:550ms" href="{prim_href}">{t["way_cta"]}</a>
        <nav class="gk-more reveal" style="--d:650ms" aria-label="{t["more_aria"]}">
          <span>{t["more"]}</span>
{secs}
        </nav>
      </div>
    </section>

    <!-- 07 · Kontakt -->
    <section class="slide slide--contact" data-theme="dark" aria-label="{t["contact_aria"]}" id="kontakt">
      <div class="px-group" data-px="0.15">
      <p class="eyebrow reveal">{t["c_eyebrow"]}</p>
      <div class="gk-person gk-person--kontakt reveal" style="--d:150ms">
        <img src="/assets/img/richard-dobrohruschka-portrait.webp" alt="Richard Dobrohruschka" width="72" height="72" loading="lazy">
        <span><strong>{t["c_person"]}</strong>Richard Dobrohruschka · {t["c_note"]}</span>
      </div>
      <p class="gk-direct reveal" style="--d:250ms"><span>{t["c_phone"]}</span> <a class="contact-phone" href="{PHONE_HREF}">{PHONE}</a> <a class="contact-phone" href="{WA}" target="_blank" rel="noopener">WhatsApp</a></p>
      <form class="contact-form" novalidate
            action="{ENDPOINT}" method="post"
            data-endpoint="{ENDPOINT}"
            data-success-url="{t["danke"]}"
            data-msg-sending="{t["sending"]}"
            data-msg-error="{t["error"]}"
            data-msg-invalid="{t["invalid"]}">
        <input type="hidden" name="lead_id" value="">
        <label class="reveal" style="--d:200ms" for="email">{t["c_label"]}</label>
        <div class="interesse-row reveal" style="--d:350ms">
          <span class="interesse-label">{t["interest"]}</span>
          <div class="chip-row" role="group" aria-label="{t["interest_aria"]}">
            <button type="button" class="chip" data-value="wohnraum" aria-pressed="true">{t["chips"][0]}</button>
            <button type="button" class="chip" data-value="gastronomie" aria-pressed="false">{t["chips"][1]}</button>
          </div>
          <input type="hidden" name="interesse" id="interesse" value="wohnraum">
        </div>
        <div class="hp-field" aria-hidden="true">
          <label for="company">{t["honeypot"]}</label>
          <input id="company" type="text" name="company" tabindex="-1" autocomplete="off">
        </div>
        <div class="contact-row reveal" style="--d:450ms">
          <input id="email" type="email" name="email" placeholder="{t["email"]}" aria-label="{t["email"]}"
                 autocomplete="email" inputmode="email" required>
        </div>
        <div class="contact-row reveal" style="--d:500ms">
          <input id="phone" type="tel" name="phone" placeholder="{t["phone"]}" aria-label="{t["phone"]}"
                 autocomplete="tel" inputmode="tel" required>
        </div>
        <div class="contact-actions reveal" style="--d:550ms">
          <button type="submit">{t["send"]}</button>
        </div>
        <p class="form-note reveal" style="--d:600ms" aria-live="polite"></p>
        <p class="gk-privacy reveal">{t["privacy_txt"]} <a href="{t["privacy"]}">{t["privacy_lbl"]}</a></p>
      </form>
      </div>
      <div class="contact-footer">
        <span class="footer-address">Royerstraße 7, 2482 Münchendorf</span><br>Vienna &middot; New York<br><a class="footer-contact" href="{PHONE_HREF}">{PHONE}</a><span class="footer-contact-sep">&middot;</span><a class="footer-contact" href="mailto:richard@richardsatelier.at">richard@richardsatelier.at</a><span class="footer-contact-sep">&middot;</span><a class="footer-contact" href="{WA}" target="_blank" rel="noopener">WhatsApp</a>
        <nav class="footer-links" aria-label="{t["footer_aria"]}">
{footer}
        </nav>
      </div>
    </section>

  </main>

  <div class="gk-sticky" aria-label="{t["sticky_aria"]}">
    <a class="call" href="{PHONE_HREF}">{t["call"]}</a>
    <a class="go" href="{prim_href}">{prim_label}</a>
  </div>
'''

if __name__ == "__main__":
    for lang in T:
        p = os.path.join(ROOT, "content", "seiten", lang, "_hub.html")
        open(p, "w", encoding="utf-8").write(build(lang))
        print("geschrieben:", os.path.relpath(p, ROOT))
