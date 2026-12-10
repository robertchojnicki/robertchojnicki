#!/usr/bin/env python3
"""Generator paneli README profilu: Mong Kok nocą, w stonowanym, formalnym wydaniu.

Rysuje pliki SVG do folderu assets/:
  naglowek.svg            nazwisko, tabliczka ulicy, sylwetka dzielnicy nocą
  sekcja-*.svg            nagłówki sekcji (§ 1, § 2, ...)
  projekt-*.svg           karty projektów
  miasto.svg              izometryczne miasto: jeden budynek na każdy dzień (kontrybucje)
  rytm.svg                rozkład pracy w tygodniu i ostatnie tygodnie
  stopka.svg              zamknięcie

Dane: kalendarz kontrybucji z GitHub GraphQL. To dane publicznego profilu, więc wystarczy
domyślny token GitHub Actions (zmienna GITHUB_TOKEN). Podgląd lokalny: --kalendarz plik.json
(wynik `gh api graphql`), bez danych: --demo. Tylko biblioteka standardowa Pythona.
"""
import base64
import datetime as dt
import json
import math
import os
import random
import sys
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

LOGIN = "robertchojnicki"
STRONA = "https://robertchojnicki.github.io"
KORZEN = Path(__file__).resolve().parent.parent
ASSETS = KORZEN / "assets"
FONTY = KORZEN / "narzedzia" / "fonty"
W = 900  # szerokość paneli

# Paleta: granat nocy, ciepła biel papieru, mosiądz jako jedyny mocny akcent
TLO = "#0e1220"
TLO2 = "#121829"
LINIA = "#263048"
TEKST = "#e8e3d8"
SZARY = "#8a93a8"
MOSIADZ = "#c8a869"
SZALWIA = "#8fb0a4"
LUPEK = "#93a9cc"
OKNO = "#e9c47e"
OKNO2 = "#f4e2b8"

PROJEKTY = [
    {
        "id": "akitara",
        "nazwa": "Akitara",
        "kolor": MOSIADZ,
        "ikona": None,
        "opis": ["Krótkie animowane filmy o prawie.", "Scenariusz i animację przygotowuje AI,", "każdy film przed publikacją ogląda człowiek."],
        "tagi": "Remotion · TypeScript · AI",
    },
    {
        "id": "redact",
        "nazwa": "Redact",
        "kolor": SZALWIA,
        "ikona": "ikony/redact.png",
        "opis": ["Pseudonimizacja danych osobowych", "w polskich pismach prawniczych, zanim", "tekst trafi do AI. Działa lokalnie."],
        "tagi": "Python · macOS · lokalnie",
    },
    {
        "id": "drokmo",
        "nazwa": "Drokmo",
        "kolor": LUPEK,
        "ikona": "ikony/drokmo.png",
        "opis": ["Asystent na pulpit macOS:", "wokselowa postać Muu, która pomaga", "w codziennej pracy przy komputerze."],
        "tagi": "Swift · Python · macOS",
    },
]


# ---------- wspólne ----------

ZAKRESY = {
    "latin": "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215",
    "latin-ext": "U+0100-024F,U+0259,U+1E00-1EFF,U+20A0-20AB,U+20AD-20CF,U+2C60-2C7F,U+A720-A7FF",
}


def font_face(rodziny):
    """Fonty (licencja OFL) osadzone w SVG: obrazki na GitHubie nie pobierają fontów z sieci."""
    css = []
    for rodzina, alias in rodziny:
        for zestaw, zakres in ZAKRESY.items():
            dane = base64.b64encode((FONTY / f"{rodzina}-{zestaw}.woff2").read_bytes()).decode()
            css.append(
                f"@font-face{{font-family:'{alias}';font-weight:100 900;"
                f"src:url(data:font/woff2;base64,{dane}) format('woff2');unicode-range:{zakres};}}"
            )
    return "".join(css)


MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
SANS = "'MR',-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
SERIF = "'FR',Georgia,'Times New Roman',serif"


def svg(h, tresc, opis="", w=W, szeryf=False):
    rodziny = [("Manrope", "MR")] + ([("Fraunces", "FR")] if szeryf else [])
    style = font_face(rodziny) + f".s{{font-family:{SANS}}} .m{{font-family:{MONO}}} .f{{font-family:{SERIF}}}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(opis)}">
<style>{style}</style>
<defs>
  <filter id="blask" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="1.6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <filter id="mgla" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="40"/></filter>
  <linearGradient id="noc" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{TLO}"/><stop offset="1" stop-color="{TLO2}"/></linearGradient>
</defs>
{tresc}
</svg>
"""


def rama(h, w=W):
    return f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="8" fill="url(#noc)" stroke="{LINIA}"/>'


def osadz_obraz(sciezka):
    p = KORZEN / sciezka
    typ = "image/svg+xml" if p.suffix == ".svg" else "image/png"
    return f"data:{typ};base64,{base64.b64encode(p.read_bytes()).decode()}"


def tekst(x, y, s, rozmiar, kolor=TEKST, klasa="s", waga=400, anchor="start", odstep=0, extra=""):
    return (f'<text x="{x}" y="{y}" class="{klasa}" font-size="{rozmiar}" font-weight="{waga}" fill="{kolor}" '
            f'text-anchor="{anchor}" letter-spacing="{odstep}em" {extra}>{escape(s)}</text>')


# ---------- nagłówek ----------

def sylwetka(x_od, x_do, podstawa, ziarno=5):
    """Ciemna sylwetka gęstej zabudowy z kilkoma zapalonymi oknami i jednym pionowym szyldem."""
    r = random.Random(ziarno)
    t = []
    x = x_od
    while x < x_do:
        szer = r.randint(26, 52)
        wys = r.randint(80, 190)
        kolor = r.choice(["#151b2c", "#181f33", "#1b2338"])
        t.append(f'<rect x="{x}" y="{podstawa - wys}" width="{szer}" height="{wys}" fill="{kolor}"/>')
        for oy in range(podstawa - wys + 10, podstawa - 8, 11):
            for ox in range(x + 5, x + szer - 6, 8):
                if r.random() < 0.16:
                    t.append(f'<rect x="{ox}" y="{oy}" width="3.5" height="5" fill="{r.choice([OKNO, OKNO, OKNO2])}" opacity="{r.uniform(.45, .9):.2f}"/>')
        x += szer + r.randint(0, 3)
    # pionowy szyld w stylu Mong Kok, stonowany: mosiężna ramka, bez migotania
    sx = x_od + 90
    t.append(f'<line x1="{sx + 34}" y1="{podstawa - 170}" x2="{sx + 14}" y2="{podstawa - 170}" stroke="#2c3550" stroke-width="2"/>')
    t.append(f'<rect x="{sx - 8}" y="{podstawa - 176}" width="24" height="118" rx="2" fill="#10151f" stroke="{MOSIADZ}" stroke-opacity=".8" filter="url(#blask)"/>')
    for i, lit in enumerate("MONGKOK"):
        t.append(tekst(sx + 4, podstawa - 158 + i * 15.5, lit, 11, MOSIADZ, klasa="f", waga=600, anchor="middle"))
    return "".join(t)


def naglowek():
    h = 250
    t = [rama(h)]
    t.append(f'<clipPath id="kadr"><rect x="1" y="1" width="{W - 2}" height="{h - 2}" rx="8"/></clipPath>')
    t.append('<g clip-path="url(#kadr)">')
    t.append(f'<ellipse cx="740" cy="250" rx="220" ry="90" fill="{OKNO}" opacity=".07" filter="url(#mgla)"/>')
    t.append(sylwetka(560, W, h))
    # delikatne przejście sylwetki w tło, żeby tekst był czytelny
    t.append(f'<linearGradient id="zanik" x1="0" x2="1"><stop offset="0" stop-color="{TLO}"/><stop offset=".55" stop-color="{TLO}" stop-opacity=".85"/><stop offset="1" stop-color="{TLO}" stop-opacity="0"/></linearGradient>')
    t.append(f'<rect x="0" y="0" width="720" height="{h}" fill="url(#zanik)"/>')
    t.append("</g>")

    # mała tabliczka ulicy przybita do narożnika budynku, jak na rogu Changsha St
    t.append(
        f'<g transform="translate(782 178)"><rect width="84" height="17" rx="1.5" fill="#d9d4c8" opacity=".9"/>'
        + tekst(42, 12, "CHANGSHA ST", 8.5, "#24262b", waga=700, anchor="middle", odstep=0.06)
        + "</g>"
    )
    t.append(tekst(W - 28, h - 18, "Mong Kok, Hongkong", 10.5, SZARY, anchor="end", odstep=0.02))

    t.append(tekst(46, 118, "Robert Chojnicki", 50, TEKST, klasa="f", waga=500, odstep=-0.01))
    t.append(f'<line x1="48" y1="142" x2="128" y2="142" stroke="{MOSIADZ}" stroke-width="2"/>')
    t.append(tekst(48, 176, "Student IV roku prawa. Buduję narzędzia z pomocą AI.", 17, TEKST, waga=500))
    t.append(tekst(48, 212, STRONA.replace("https://", ""), 13, MOSIADZ, waga=500))
    return svg(h, "\n".join(t), opis="Robert Chojnicki. Student IV roku prawa. Buduję narzędzia z pomocą AI.", szeryf=True)


def sekcja(numer, nazwa, podpis):
    h = 64
    szer_nazwy = 26 + len(nazwa) * 11.5
    t = [
        f'<rect x="0" y="0" width="{W}" height="{h}" fill="{TLO}"/>',
        tekst(30, 41, f"§ {numer}", 18, MOSIADZ, klasa="f", waga=600),
        tekst(70, 41, nazwa, 21, TEKST, klasa="f", waga=500),
        f'<line x1="{70 + szer_nazwy:.0f}" y1="35" x2="{W - 30}" y2="35" stroke="{LINIA}" stroke-width="1"/>',
    ]
    return svg(h, "\n".join(t), opis=f"Sekcja {numer}: {nazwa}", szeryf=True)


def karta(p):
    w, h = 300, 228
    k = p["kolor"]
    linie = "".join(tekst(24, 132 + i * 19, l, 12.4, TEKST, waga=500) for i, l in enumerate(p["opis"]))
    if p["ikona"]:
        glowa = f'<image x="24" y="28" width="56" height="56" href="{osadz_obraz(p["ikona"])}"/>' + tekst(96, 64, p["nazwa"], 22, TEKST, klasa="f", waga=500)
    else:  # bez wymyślonej ikony: sama nazwa
        glowa = tekst(24, 64, p["nazwa"], 26, TEKST, klasa="f", waga=500)
    tresc = f"""
<rect x="2" y="2" width="{w - 4}" height="{h - 4}" rx="8" fill="url(#noc)" stroke="{LINIA}"/>
<rect x="24" y="100" width="28" height="2" fill="{k}"/>
{glowa}
{linie}
{tekst(24, h - 22, p['tagi'].replace(' · ', ', '), 11, SZARY)}
"""
    return svg(h, tresc, opis=f"Projekt {p['nazwa']}: " + " ".join(p["opis"]), w=w, szeryf=True)


# ---------- dane ----------

def pobierz_kalendarz():
    if "--kalendarz" in sys.argv:
        plik = sys.argv[sys.argv.index("--kalendarz") + 1]
        return json.loads(Path(plik).read_text())["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    token = os.environ.get("GITHUB_TOKEN")
    if not token or "--demo" in sys.argv:
        return None
    zapytanie = {
        "query": "query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{totalContributions "
        "weeks{contributionDays{date contributionCount weekday}}}}}}",
        "variables": {"l": LOGIN},
    }
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps(zapytanie).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "profil-generator"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        dane = json.load(r)
    return dane["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def kalendarz_demo():
    r = random.Random(3)
    dzis = dt.date.today()
    start = dzis - dt.timedelta(days=364 + (dzis.weekday() + 1) % 7)
    tygodnie, tydz = [], []
    for i in range((dzis - start).days + 1):
        d = start + dt.timedelta(days=i)
        n = 0 if r.random() < 0.45 else int(r.expovariate(1 / 6))
        tydz.append({"date": d.isoformat(), "contributionCount": n, "weekday": (d.weekday() + 1) % 7})
        if len(tydz) == 7:
            tygodnie.append({"contributionDays": tydz})
            tydz = []
    if tydz:
        tygodnie.append({"contributionDays": tydz})
    return {"totalContributions": sum(d["contributionCount"] for w in tygodnie for d in w["contributionDays"]), "weeks": tygodnie}


def statystyki(dni):
    aktywne = [d for d in dni if d["contributionCount"] > 0]
    naj = max(dni, key=lambda d: d["contributionCount"])
    seria = najseria = 0
    for d in dni:
        seria = seria + 1 if d["contributionCount"] > 0 else 0
        najseria = max(najseria, seria)
    return {"aktywne": len(aktywne), "naj": naj, "najseria": najseria}


def okno_ulicy(wszystkie):
    """Ulica zaczyna się 2 tygodnie przed pracą (min. 12 tygodni); stare pojedyncze commity jej nie rozciągają."""
    aktywny = [any(d["contributionCount"] for d in w["contributionDays"]) for w in wszystkie]
    pierwszy, przerwa = len(wszystkie) - 1, 0
    for i in range(len(wszystkie) - 1, -1, -1):
        if aktywny[i]:
            pierwszy, przerwa = i, 0
        else:
            przerwa += 1
            if przerwa > 6 and pierwszy < len(wszystkie) - 1:
                break
    return wszystkie[max(0, min(pierwszy - 2, len(wszystkie) - 12)):]


MIESIACE = ["sty", "lut", "mar", "kwi", "maj", "cze", "lip", "sie", "wrz", "paź", "lis", "gru"]
MIESIACE_D = ["stycznia", "lutego", "marca", "kwietnia", "maja", "czerwca", "lipca", "sierpnia", "września", "października", "listopada", "grudnia"]
DNI = ["nd", "pn", "wt", "śr", "cz", "pt", "sb"]


def liczba(n):
    return f"{n:,}".replace(",", " ")


# ---------- miasto ----------

def miasto(kal):
    h = 470
    wszystkie = kal["weeks"]
    dni = [d for w in wszystkie for d in w["contributionDays"]]
    st = statystyki(dni)
    tygodnie = okno_ulicy(wszystkie)
    maks = max(1, st["naj"]["contributionCount"])

    n_tyg = len(tygodnie)
    a = min(24.0, 560 / (n_tyg + 9))  # pół szerokości kafla
    b = a * 0.5
    x0 = 450 - ((n_tyg + 1.5) - 9) * a / 2
    y0 = 222 - (n_tyg + 7) * b / 2

    def iso(tx, ty):
        return x0 + (tx - ty) * a, y0 + (tx + ty) * b

    pts = lambda ps: " ".join(f"{x:.1f},{y:.1f}" for x, y in ps)
    r = random.Random(11)
    t = [rama(h)]
    t.append(f'<ellipse cx="380" cy="300" rx="320" ry="110" fill="{OKNO}" opacity=".06" filter="url(#mgla)"/>')

    t.append(f'<polygon points="{pts([iso(-1, -1), iso(n_tyg + .5, -1), iso(n_tyg + .5, 8), iso(-1, 8)])}" fill="#111626" stroke="{LINIA}"/>')
    q1, q2 = iso(-1, 7.15), iso(n_tyg + 0.5, 7.15)
    t.append(f'<line x1="{q1[0]:.1f}" y1="{q1[1]:.1f}" x2="{q2[0]:.1f}" y2="{q2[1]:.1f}" stroke="{MOSIADZ}" stroke-opacity=".3" stroke-dasharray="6 8"/>')

    budynki = sorted(
        (tx + d["weekday"], tx, d["weekday"], d["contributionCount"], d["date"])
        for tx, w in enumerate(tygodnie) for d in w["contributionDays"]
    )
    szyldy_dla = [d["date"] for d in sorted(dni, key=lambda d: -d["contributionCount"])[:6] if d["contributionCount"] > 0]
    kolory_szyldow = [MOSIADZ, SZALWIA, LUPEK, MOSIADZ, SZALWIA, LUPEK]

    for _, tx, ty, n, data in budynki:
        cx, cy = iso(tx + 0.5, ty + 0.5)
        sz = a * 0.86
        bz = b * 0.86
        if n == 0:
            t.append(f'<polygon points="{pts([(cx, cy - bz), (cx + sz, cy), (cx, cy + bz), (cx - sz, cy)])}" fill="#171d30"/>')
            continue
        wys = 4 + 170 * math.sqrt(n / maks)
        top = [(cx, cy - bz - wys), (cx + sz, cy - wys), (cx, cy + bz - wys), (cx - sz, cy - wys)]
        lewa = [(cx - sz, cy - wys), (cx, cy + bz - wys), (cx, cy + bz), (cx - sz, cy)]
        prawa = [(cx, cy + bz - wys), (cx + sz, cy - wys), (cx + sz, cy), (cx, cy + bz)]
        t.append(f'<polygon points="{pts(lewa)}" fill="#1a2135"/>')
        t.append(f'<polygon points="{pts(prawa)}" fill="#232c45"/>')
        t.append(f'<polygon points="{pts(top)}" fill="#2f3a58"/>')
        # okna: ciepłe światło, część zgaszona
        jasnosc = 0.35 + 0.65 * (n / maks) ** 0.5
        kolumny = max(2, int(sz // 3.2))
        nachylenie = bz / sz
        for pz in range(int(wys // 6)):
            for strona in ("l", "p"):
                for kol in range(kolumny):
                    if r.random() > 0.34 * jasnosc + 0.1:
                        continue
                    if strona == "l":
                        ox = cx - sz + 1.6 + kol * (sz - 3.2) / max(1, kolumny - 1) * 0.9
                        oy = cy - 4 - pz * 6 + nachylenie * (ox - (cx - sz))
                    else:
                        ox = cx + 1.6 + kol * (sz - 3.2) / max(1, kolumny - 1) * 0.9
                        oy = cy + bz - 4 - pz * 6 - nachylenie * (ox - cx)
                    t.append(f'<rect x="{ox:.1f}" y="{oy:.1f}" width="1.6" height="2.4" fill="{r.choice([OKNO, OKNO, OKNO2])}" opacity="{0.5 + 0.45 * r.random():.2f}"/>')
        # szyld na najbardziej pracowitych dniach: płyta wysunięta prostopadle z frontu budynku,
        # jak szyldy nad ulicami Mong Kok; rama w kolorze akcentu, spokojna poświata
        if data in szyldy_dla and wys > 40:
            k = kolory_szyldow[szyldy_dla.index(data)]
            # punkt mocowania na krawędzi frontowej (wspólnej dla obu ścian)
            mx, my = cx, cy + bz - wys * 0.62
            dl, wy = a * 1.15, min(34, wys * 0.32)  # wysięg i wysokość płyty
            dx, dy = -dl, dl * nachylenie  # kierunek: od budynku w stronę ulicy (wzdłuż ściany lewej odwrotnie)
            plyta = [(mx - 2, my), (mx - 2 + dx, my + dy), (mx - 2 + dx, my + dy + wy), (mx - 2, my + wy)]
            t.append(f'<line x1="{mx:.1f}" y1="{my - 3:.1f}" x2="{mx + dx * .9:.1f}" y2="{my + dy * .9 - 3:.1f}" stroke="#3a4360" stroke-width="1"/>')
            t.append(f'<polygon points="{pts(plyta)}" fill="#0f1422" stroke="{k}" stroke-width="1.2" filter="url(#blask)"/>')
            for j in range(3):
                lx0, ly0 = mx - 2 + dx * 0.25, my + wy * (0.3 + j * 0.22) + dy * 0.25
                lx1, ly1 = mx - 2 + dx * 0.75, my + wy * (0.3 + j * 0.22) + dy * 0.75
                t.append(f'<line x1="{lx0:.1f}" y1="{ly0:.1f}" x2="{lx1:.1f}" y2="{ly1:.1f}" stroke="{k}" stroke-opacity=".75" stroke-width="1.1"/>')

    ostatni = None
    for tx, w in enumerate(tygodnie):
        d0 = dt.date.fromisoformat(w["contributionDays"][0]["date"])
        if d0.month != ostatni and d0.day <= 7:
            ostatni = d0.month
            x, y = iso(tx, 8.4)
            t.append(f'<text x="{x:.0f}" y="{y + 10:.0f}" class="m" font-size="9.5" fill="{SZARY}" transform="rotate(26.6 {x:.0f} {y + 10:.0f})">{MIESIACE[d0.month - 1]}</text>')

    naj = st["naj"]
    data_naj = dt.date.fromisoformat(naj["date"])
    wiersze = [
        (liczba(kal["totalContributions"]), "kontrybucji w ostatnim roku"),
        (str(st["aktywne"]), "dni z aktywnością"),
        (str(naj["contributionCount"]), f"rekord dnia, {data_naj.day} {MIESIACE_D[data_naj.month - 1]}"),
        (str(st["najseria"]), "dni najdłuższej serii"),
    ]
    t.append(f'<line x1="34" y1="372" x2="{W - 34}" y2="372" stroke="{LINIA}"/>')
    for i, (wartosc, podpis) in enumerate(wiersze):
        x = 34 + i * (W - 68) / 4
        t.append(tekst(x, 414, wartosc, 28, TEKST, klasa="f", waga=500))
        t.append(tekst(x, 436, podpis, 12, SZARY))

    t.append(tekst(34, 40, f"Każdy budynek to jeden dzień z ostatnich {n_tyg} tygodni, wysokość odpowiada liczbie kontrybucji.", 12, SZARY))
    return svg(h, "\n".join(t), szeryf=True,
               opis=f"Miasto z kontrybucji: {kal['totalContributions']} kontrybucji w ostatnim roku, {st['aktywne']} dni pracy, najdłuższa seria {st['najseria']} dni.")


# ---------- rytm pracy (bez dodatkowego tokenu) ----------

def rytm(kal):
    h = 250
    dni = [d for w in kal["weeks"] for d in w["contributionDays"]]
    t = [rama(h)]

    # lewa część: dni tygodnia, od poniedziałku
    suma = [0] * 7
    for d in dni:
        suma[d["weekday"]] += d["contributionCount"]
    kolejnosc = [1, 2, 3, 4, 5, 6, 0]
    mx = max(1, max(suma))
    t.append(tekst(34, 42, "Dni tygodnia", 14.5, TEKST, waga=600))
    t.append(tekst(34, 60, "kontrybucje z ostatniego roku według dnia", 11, SZARY))
    for i, wd in enumerate(kolejnosc):
        y = 84 + i * 20
        dl = 250 * suma[wd] / mx
        t.append(tekst(34, y + 9, DNI[wd], 11, SZARY))
        t.append(f'<rect x="62" y="{y}" width="250" height="11" rx="2" fill="#151b2c"/>')
        t.append(f'<rect x="62" y="{y}" width="{max(1.5, dl):.1f}" height="11" rx="2" fill="{MOSIADZ}" opacity="{0.45 + 0.55 * suma[wd] / mx:.2f}"/>')
        t.append(tekst(322, y + 9, liczba(suma[wd]), 11, TEKST))

    # prawa część: tygodnie na ulicy
    tygodnie = okno_ulicy(kal["weeks"])
    sumy = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in tygodnie]
    mt = max(1, max(sumy))
    x_od, x_do, dol, gora = 430, W - 40, 210, 84
    t.append(tekst(x_od, 42, "Tydzień po tygodniu", 14.5, TEKST, waga=600))
    t.append(tekst(x_od, 60, f"suma kontrybucji w każdym z {len(tygodnie)} ostatnich tygodni", 11, SZARY))
    krok = (x_do - x_od) / len(sumy)
    for i, s in enumerate(sumy):
        wys = (dol - gora) * s / mt
        t.append(f'<rect x="{x_od + i * krok + 2:.1f}" y="{dol - max(1.5, wys):.1f}" width="{krok - 4:.1f}" height="{max(1.5, wys):.1f}" rx="1.5" fill="{SZALWIA if i == len(sumy) - 1 else MOSIADZ}" opacity="{0.45 + 0.55 * s / mt:.2f}"/>')
    t.append(f'<line x1="{x_od}" y1="{dol + .5}" x2="{x_do}" y2="{dol + .5}" stroke="{LINIA}"/>')
    d_pierwszy = dt.date.fromisoformat(tygodnie[0]["contributionDays"][0]["date"])
    t.append(tekst(x_od, dol + 18, f"{d_pierwszy.day} {MIESIACE[d_pierwszy.month - 1]}", 10, SZARY))
    t.append(tekst(x_do, dol + 18, "ten tydzień", 10, SZALWIA, anchor="end"))
    return svg(h, "\n".join(t), opis="Rytm pracy: rozkład kontrybucji na dni tygodnia i ostatnie tygodnie.")


def stopka():
    h = 70
    t = [
        f'<rect x="0" y="0" width="{W}" height="{h}" fill="{TLO}"/>',
        f'<line x1="30" y1="20" x2="{W - 30}" y2="20" stroke="{LINIA}"/>',
        tekst(30, 48, "22°19′ N, 114°10′ E", 11.5, SZARY, klasa="m"),
        tekst(W - 30, 48, f"stan na {dt.date.today().day} {MIESIACE_D[dt.date.today().month - 1]} {dt.date.today().year}", 11.5, SZARY, anchor="end"),
    ]
    return svg(h, "\n".join(t), opis="Stopka")


def main():
    ASSETS.mkdir(exist_ok=True)
    kal = pobierz_kalendarz() or kalendarz_demo()
    pliki = {
        "naglowek.svg": naglowek(),
        "sekcja-projekty.svg": sekcja(1, "Projekty", ""),
        "sekcja-miasto.svg": sekcja(2, "Aktywność", ""),
        "sekcja-rytm.svg": sekcja(3, "Rytm pracy", ""),
        "miasto.svg": miasto(kal),
        "rytm.svg": rytm(kal),
        "stopka.svg": stopka(),
    }
    for p in PROJEKTY:
        pliki[f"projekt-{p['id']}.svg"] = karta(p)
    for nazwa, tresc in pliki.items():
        (ASSETS / nazwa).write_text(tresc, encoding="utf-8")
        print(f"{nazwa}: {len(tresc) // 1024} KB")


if __name__ == "__main__":
    main()
