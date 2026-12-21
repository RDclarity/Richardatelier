# Bereich „Das Gesamtkonzept“ (/gesamtkonzept/)

Philosophie-Bereich der Website: 59 Themenseiten, 7 Bereichsübersichten, 1 Hub.
Bewusst ohne Preise, Referenzen, Kundenstimmen und neue Fotos.

- Struktur und Reihenfolge: `sections.json` (Bereiche → Seiten: slug, Navigationstitel, Kurzbeschreibung)
- Texte: `de/_hub.md` und `de/<bereich>--<slug>.md` (Frontmatter: title, description, lede, hero, hero_alt, magazin, leistung, cta)
- Bauen: `python3 tools/build_seiten.py` (prüfen ohne Schreiben: `--check`)
  Erzeugt HTML, Sitemap-Einträge, llms.txt-Abschnitt und den Menüpunkt „Gesamtkonzept“ auf allen deutschen Seiten.
- Hub-Seite als Foliendeck (Stil der Startseite): `de/_hub.html` (Inhalt), `de/_hub.md` (nur Titel/Beschreibung), `assets/gesamtkonzept.css`. Bauen: `--hub`
- Neue Seite: Eintrag in `sections.json` ergänzen, passende `.md` anlegen, bauen.

| Bereich | URL | Seiten |
|---|---|---|
| Philosophie | /gesamtkonzept/philosophie/ | 10 |
| Die Bausteine | /gesamtkonzept/bausteine/ | 12 |
| Die Räume | /gesamtkonzept/raeume/ | 12 |
| Das Zuhause | /gesamtkonzept/zuhause/ | 8 |
| Lebensphasen | /gesamtkonzept/leben/ | 6 |
| Gewerbliche Räume | /gesamtkonzept/gewerbe/ | 5 |
| Der Weg | /gesamtkonzept/ablauf/ | 6 |
