#!/usr/bin/env python3
"""Generator paneli README profilu: nocne miasto w stonowanym, formalnym wydaniu.

Rysuje pliki SVG do folderu assets/, każdy panel w dwóch motywach: *-jasny.svg („Porcelana”)
i *-ciemny.svg („Atrament”). README wstawia oba z dopiskami #gh-light-mode-only / #gh-dark-mode-only.
  naglowek-*.svg          nazwisko, dwa zdania, adres strony (po prawej wróci później pętla makiety 3D)
  sekcja-*-*.svg          nagłówki sekcji (sama nazwa, bez paragrafu)
  projekt-*-*.svg         karty projektów
  aktywnosc-*.svg         cztery liczby z kalendarza kontrybucji (rok, dni, rekord, seria)
  rytm-*.svg              rozkład pracy w tygodniu i ostatnie tygodnie
  warsztat-*.svg          narzędzia i sposób pracy
  stopka-*.svg            zamknięcie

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

# Paleta Porcelana/Atrament: dwa motywy, rdzeń to kobalt #3f6fd8 i nocny błękit #5b8def.
# skala: dane od małych do dużych; linia: obrysy i kreski (pierwszy stopień skali).
MOTYWY = {
    "jasny": {  # „Porcelana”
        "tlo": "#fafbfd", "tekst": "#1a2a52", "szary": "#7a86a3", "akcent": "#3f6fd8", "kafel": "#edf1f8",
        "skala": ["#dfe7f7", "#9cb6ec", "#5b8def", "#3f6fd8"],
    },
    "ciemny": {  # „Atrament”
        "tlo": "#0a1628", "tekst": "#f2f4f7", "szary": "#8e9bb3", "akcent": "#5b8def", "kafel": "#132340",
        "skala": ["#1c2f55", "#3f6fd8", "#5b8def", "#c8d3e6"],
    },
}


class Motyw(dict):
    """Kolory bieżącego motywu, dostępne jako M.tlo, M.akcent itd."""
    __getattr__ = dict.__getitem__


M = Motyw()


def ustaw_motyw(nazwa):
    M.clear()
    M.update(MOTYWY[nazwa])
    M["linia"] = M["skala"][0]


ustaw_motyw("ciemny")

# Teksty grafik po angielsku (decyzja właściciela 10.12.2026). Aplikacja działająca po polsku dostaje
# krótką etykietę języka: pole "po_polsku" w danych projektu.
ETYKIETA_PL = "Polish-language app"

PROJEKTY = [
    {
        "id": "akitara",
        "nazwa": "Akitara",
        "ikona": None,
        "opis": ["A studio for short animated films,", "run by two people for several themed", "channels. AI agents write the scripts", "and do the animation; a person approves", "every film before it is published."],
        "tagi": "Remotion · TypeScript · AI agents",
        "po_polsku": False,
    },
    {
        "id": "redact",
        "nazwa": "Redact",
        "ikona": "ikony/redact.png",
        "opis": ["Replaces personal data in Polish legal", "documents with labels such as [PESEL],", "so it can be pasted into an AI tool.", "Works offline, on macOS and Windows."],
        "tagi": "Python · spaCy · offline",
        "po_polsku": True,
    },
    {
        "id": "drokmo",
        "nazwa": "Drokmo",
        "ikona": "ikony/drokmo.png",
        "opis": ["An AI assistant on the Mac desktop,", "drawn as a voxel macaque (Muu takes", "the night shift). Chat, calendar, mail,", "document checks and a morning paper."],
        "tagi": "Swift · Python · Claude",
        "po_polsku": True,
    },
]


# ---------- wspólne ----------

ZAKRESY = {
    # zakresy z css2 Google Fonts (10.12.2026), takie same dla Newsreader i Public Sans
    "latin": "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD",
    "latin-ext": "U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C4,U+2113,U+2C60-2C7F,U+A720-A7FF",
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
SANS = "'PS',-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
SERIF = "'NR',Georgia,'Times New Roman',serif"


def svg(h, tresc, opis="", w=W, szeryf=False, css=""):
    # Public Sans (tekst, 400/500) i Newsreader (szeryf, 600); pliki woff2 i licencje OFL w narzedzia/fonty/
    rodziny = [("PublicSans", "PS")] + ([("Newsreader", "NR")] if szeryf else [])
    style = font_face(rodziny) + f".s{{font-family:{SANS}}} .m{{font-family:{MONO}}} .f{{font-family:{SERIF}}}" + css
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(opis)}">
<style>{style}</style>
<defs>
  <filter id="blask" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="1.6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <linearGradient id="noc" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{M.tlo}"/><stop offset="1" stop-color="{M.kafel}" stop-opacity=".6"/></linearGradient>
</defs>
{tresc}
</svg>
"""


def rama(h, w=W):
    return f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="8" fill="url(#noc)" stroke="{M.linia}"/>'


def osadz_obraz(sciezka):
    p = KORZEN / sciezka
    typ = "image/svg+xml" if p.suffix == ".svg" else "image/png"
    return f"data:{typ};base64,{base64.b64encode(p.read_bytes()).decode()}"


def tekst(x, y, s, rozmiar, kolor=None, klasa="s", waga=400, anchor="start", odstep=0, extra=""):
    return (f'<text x="{x}" y="{y}" class="{klasa}" font-size="{rozmiar}" font-weight="{waga}" fill="{kolor or M.tekst}" '
            f'text-anchor="{anchor}" letter-spacing="{odstep}em" {extra}>{escape(s)}</text>')


# ---------- nagłówek ----------

def naglowek():
    """Sam tekst, wyśrodkowany. Po prawej wróci później pętla makiety 3D (po skończeniu strony 3D);
    wtedy tekst wraca do lewej krawędzi."""
    h = 228
    t = [rama(h)]
    t.append(tekst(W / 2, 96, "Robert Chojnicki", 48, None, klasa="f", waga=600, anchor="middle", odstep=-0.01))
    t.append(f'<line x1="{W / 2 - 40:.0f}" y1="120" x2="{W / 2 + 40:.0f}" y2="120" stroke="{M.akcent}" stroke-width="2"/>')
    t.append(tekst(W / 2, 156, "4th-year law student. I build tools with AI.", 17, M.tekst, waga=500, anchor="middle"))
    t.append(tekst(W / 2, 190, STRONA.replace("https://", ""), 13, M.akcent, waga=500, anchor="middle"))
    return svg(h, "\n".join(t), opis="Robert Chojnicki. 4th-year law student. I build tools with AI.", szeryf=True)


# szerokość nazw sekcji (Newsreader 600, 21 px), zmierzona w przeglądarce 10.12.2026
SZEROKOSC_SEKCJI = {"Projects": 76, "Activity": 77, "Work rhythm": 129, "Toolkit": 68}


def sekcja(nazwa):
    """Nagłówek sekcji: sama nazwa (bez paragrafu i numeru) i cienka linia do prawej krawędzi."""
    h = 64
    szer_nazwy = SZEROKOSC_SEKCJI.get(nazwa, len(nazwa) * 10.5) + 32  # linia 32 px za nazwą
    t = [
        f'<rect x="0" y="0" width="{W}" height="{h}" fill="{M.tlo}"/>',
        tekst(30, 41, nazwa, 21, None, klasa="f", waga=600),
        f'<line x1="{30 + szer_nazwy:.0f}" y1="35" x2="{W - 30}" y2="35" stroke="{M.linia}" stroke-width="1"/>',
    ]
    return svg(h, "\n".join(t), opis=nazwa, szeryf=True)


def karta(p):
    w, h = 300, 266
    linie = "".join(tekst(24, 132 + i * 19, l, 12.4, M.tekst, waga=500) for i, l in enumerate(p["opis"]))
    if p["ikona"]:
        glowa = f'<image x="24" y="28" width="56" height="56" href="{osadz_obraz(p["ikona"])}"/>' + tekst(96, 64, p["nazwa"], 22, None, klasa="f", waga=600)
        x_nazwy = 96
    else:  # bez wymyślonej ikony: sama nazwa
        glowa = tekst(24, 64, p["nazwa"], 26, None, klasa="f", waga=600)
        x_nazwy = 24
    if p["po_polsku"]:  # krótka etykieta pod nazwą, w akcencie, jak podpis
        glowa += tekst(x_nazwy, 83, ETYKIETA_PL, 10.5, M.akcent, waga=500, odstep=0.02)
    tresc = f"""
<rect x="2" y="2" width="{w - 4}" height="{h - 4}" rx="8" fill="url(#noc)" stroke="{M.linia}"/>
<rect x="24" y="100" width="28" height="2" fill="{M.akcent}"/>
{glowa}
{linie}
{tekst(24, h - 22, p['tagi'].replace(' · ', ', '), 11, M.szary)}
"""
    return svg(h, tresc, opis=f"Project {p['nazwa']}: " + " ".join(p["opis"]) + (f" {ETYKIETA_PL}." if p["po_polsku"] else ""), w=w, szeryf=True)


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


MIESIACE = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MIESIACE_D = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
DNI = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]


def liczba(n):
    return f"{n:,}"


def data_ang(d):
    return f"{MIESIACE_D[d.month - 1]} {d.day}"


# ---------- aktywność ----------

# Słupki aktywności: własna skala od granatu do błękitu, od małych do dużych wartości;
# to kolor wierzchu, ściany boczne ciemniejsze tylko jasnością. Ta sama w obu motywach.
SLUPKI = ["#193c82", "#195ad2", "#1978dc", "#1996e6"]
SCIANA_PRAWA, SCIANA_LEWA = 0.84, 0.70


def przyciemnij(kolor, f):
    return "#" + "".join(f"{round(int(kolor[i:i + 2], 16) * f):02x}" for i in (1, 3, 5))


# Jednorazowe, spokojne wyrastanie słupków przy wczytaniu.
ROSNIE = (".slupek{transform-box:fill-box;transform-origin:bottom;animation:rosnie 1.4s ease-out both}"
          "@keyframes rosnie{from{transform:scaleY(0)}to{transform:scaleY(1)}}"
          "@media (prefers-reduced-motion:reduce){.slupek{animation:none}}")


def aktywnosc(kal):
    """Izometryczna siatka dni z ostatnich tygodni: na każdy dzień z kontrybucjami gładki słupek
    (prostopadłościan w skali SLUPKI, ściany różnią się tylko jasnością), pod spodem cztery liczby."""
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
    t = [rama(h)]
    t.append(f'<polygon points="{pts([iso(-1, -1), iso(n_tyg + .5, -1), iso(n_tyg + .5, 8), iso(-1, 8)])}" fill="{M.kafel}" stroke="{M.linia}"/>')

    # od tyłu do przodu, żeby bliższe słupki zasłaniały dalsze
    kolejnosc = sorted((tx + d["weekday"], tx, d["weekday"], d["contributionCount"])
                       for tx, w in enumerate(tygodnie) for d in w["contributionDays"])
    sz, bz = a * 0.86, b * 0.86
    for _, tx, ty, n in kolejnosc:
        cx, cy = iso(tx + 0.5, ty + 0.5)
        if n == 0:
            t.append(f'<polygon points="{pts([(cx, cy - bz), (cx + sz, cy), (cx, cy + bz), (cx - sz, cy)])}" fill="{M.linia}"/>')
            continue
        wys = 4 + 170 * math.sqrt(n / maks)
        kolor = SLUPKI[min(3, int(4 * math.sqrt(n / maks)))]
        top = [(cx, cy - bz - wys), (cx + sz, cy - wys), (cx, cy + bz - wys), (cx - sz, cy - wys)]
        lewa = [(cx - sz, cy - wys), (cx, cy + bz - wys), (cx, cy + bz), (cx - sz, cy)]
        prawa = [(cx, cy + bz - wys), (cx + sz, cy - wys), (cx + sz, cy), (cx, cy + bz)]
        t.append(f'<g class="slupek" style="animation-delay:{tx * 0.05:.2f}s">'
                 f'<polygon points="{pts(lewa)}" fill="{przyciemnij(kolor, SCIANA_LEWA)}"/>'
                 f'<polygon points="{pts(prawa)}" fill="{przyciemnij(kolor, SCIANA_PRAWA)}"/>'
                 f'<polygon points="{pts(top)}" fill="{kolor}"/></g>')

    ostatni = None
    for tx, w in enumerate(tygodnie):
        d0 = dt.date.fromisoformat(w["contributionDays"][0]["date"])
        if d0.month != ostatni and d0.day <= 7:
            ostatni = d0.month
            x, y = iso(tx, 8.4)
            t.append(f'<text x="{x:.0f}" y="{y + 10:.0f}" class="s" font-size="10" fill="{M.szary}" transform="rotate(26.6 {x:.0f} {y + 10:.0f})">{MIESIACE[d0.month - 1]}</text>')

    naj = st["naj"]
    data_naj = dt.date.fromisoformat(naj["date"])
    wiersze = [
        (liczba(kal["totalContributions"]), "contributions in the last year"),
        (str(st["aktywne"]), "active days"),
        (str(naj["contributionCount"]), f"best day, {data_ang(data_naj)}"),
        (str(st["najseria"]), "days in the longest streak"),
    ]
    t.append(f'<line x1="34" y1="372" x2="{W - 34}" y2="372" stroke="{M.linia}"/>')
    szer = (W - 68) / len(wiersze)
    for i, (wartosc, podpis) in enumerate(wiersze):
        x = 34 + i * szer
        t.append(tekst(x, 414, wartosc, 30, None, klasa="f", waga=600))
        t.append(tekst(x, 438, podpis, 12, M.szary))

    t.append(tekst(34, 40, f"Each bar is one day from the last {n_tyg} weeks; its height shows the number of contributions.", 12, M.szary))
    return svg(h, "\n".join(t), szeryf=True, css=ROSNIE,
               opis=f"Activity: {liczba(kal['totalContributions'])} contributions in the last year, {st['aktywne']} active days, "
                    f"best day {naj['contributionCount']}, longest streak {st['najseria']} days.")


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
    t.append(tekst(34, 42, "Days of the week", 14.5, M.tekst, waga=500))
    t.append(tekst(34, 60, "contributions in the last year, by weekday", 11, M.szary))
    for i, wd in enumerate(kolejnosc):
        y = 84 + i * 20
        dl = 250 * suma[wd] / mx
        t.append(tekst(34, y + 9, DNI[wd], 11, M.szary))
        t.append(f'<rect x="62" y="{y}" width="250" height="11" rx="2" fill="{M.kafel}"/>')
        t.append(f'<rect x="62" y="{y}" width="{max(1.5, dl):.1f}" height="11" rx="2" fill="{M.akcent}" opacity="{0.45 + 0.55 * suma[wd] / mx:.2f}"/>')
        t.append(tekst(322, y + 9, liczba(suma[wd]), 11, M.tekst))

    # prawa część: tygodnie na ulicy
    tygodnie = okno_ulicy(kal["weeks"])
    sumy = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in tygodnie]
    mt = max(1, max(sumy))
    x_od, x_do, dol, gora = 430, W - 40, 210, 84
    t.append(tekst(x_od, 42, "Week by week", 14.5, M.tekst, waga=500))
    t.append(tekst(x_od, 60, f"total contributions in each of the last {len(tygodnie)} weeks", 11, M.szary))
    krok = (x_do - x_od) / len(sumy)
    for i, s in enumerate(sumy):
        wys = (dol - gora) * s / mt
        t.append(f'<rect x="{x_od + i * krok + 2:.1f}" y="{dol - max(1.5, wys):.1f}" width="{krok - 4:.1f}" height="{max(1.5, wys):.1f}" rx="1.5" fill="{M.tekst if i == len(sumy) - 1 else M.akcent}" opacity="{0.45 + 0.55 * s / mt:.2f}"/>')
    t.append(f'<line x1="{x_od}" y1="{dol + .5}" x2="{x_do}" y2="{dol + .5}" stroke="{M.linia}"/>')
    d_pierwszy = dt.date.fromisoformat(tygodnie[0]["contributionDays"][0]["date"])
    t.append(tekst(x_od, dol + 18, f"{MIESIACE[d_pierwszy.month - 1]} {d_pierwszy.day}", 10, M.szary))
    t.append(tekst(x_do, dol + 18, "this week", 10, M.tekst, anchor="end"))
    return svg(h, "\n".join(t), opis="Work rhythm: contributions by day of the week and over recent weeks.")


WARSZTAT = [
    ("Languages", ["Python", "TypeScript", "Swift", "JavaScript"]),
    ("Visuals and motion", ["Remotion", "Three.js", "Blender"]),
    ("AI", ["Claude Code", "AI agents with evals", "spaCy"]),
    ("How I work", ["issue, branch, pull request", "test first, then code", "two reviews of every change"]),
]


def warsztat():
    h = 196
    t = [rama(h)]
    szer = (W - 68) / len(WARSZTAT)
    for i, (grupa, pozycje) in enumerate(WARSZTAT):
        x = 34 + i * szer
        if i:
            t.append(f'<line x1="{x - 16:.0f}" y1="34" x2="{x - 16:.0f}" y2="{h - 34}" stroke="{M.linia}"/>')
        t.append(tekst(x, 50, grupa, 15, M.akcent, klasa="f", waga=600))
        for j, poz in enumerate(pozycje):
            t.append(tekst(x, 84 + j * 24, poz, 13, M.tekst, waga=500))
    return svg(h, "\n".join(t), szeryf=True, opis="Toolkit. " + " ".join(f"{g}: {', '.join(p)}." for g, p in WARSZTAT))


def stopka():
    h = 64
    t = [
        f'<rect x="0" y="0" width="{W}" height="{h}" fill="{M.tlo}"/>',
        f'<line x1="30" y1="20" x2="{W - 30}" y2="20" stroke="{M.linia}"/>',
        tekst(30, 46, f"as of {data_ang(dt.date.today())}, {dt.date.today().year}", 10.5, M.szary),
    ]
    return svg(h, "\n".join(t), opis="Footer")


def panele_motywu(kal):
    pliki = {
        "naglowek.svg": naglowek(),
        "sekcja-projekty.svg": sekcja("Projects"),
        "sekcja-aktywnosc.svg": sekcja("Activity"),
        "sekcja-rytm.svg": sekcja("Work rhythm"),
        "aktywnosc.svg": aktywnosc(kal),
        "rytm.svg": rytm(kal),
        "sekcja-warsztat.svg": sekcja("Toolkit"),
        "warsztat.svg": warsztat(),
        "stopka.svg": stopka(),
    }
    for p in PROJEKTY:
        pliki[f"projekt-{p['id']}.svg"] = karta(p)
    return pliki


def panele(kal):
    """Wszystkie panele w obu motywach: {"naglowek-jasny.svg": "<svg ...", ...}."""
    wynik = {}
    for motyw in MOTYWY:
        ustaw_motyw(motyw)
        for nazwa, tresc in panele_motywu(kal).items():
            wynik[nazwa.replace(".svg", f"-{motyw}.svg")] = tresc
    ustaw_motyw("ciemny")
    return wynik


def main():
    ASSETS.mkdir(exist_ok=True)
    kal = pobierz_kalendarz() or kalendarz_demo()
    for nazwa, tresc in panele(kal).items():
        (ASSETS / nazwa).write_text(tresc, encoding="utf-8")
        print(f"{nazwa}: {len(tresc) // 1024} KB")


if __name__ == "__main__":
    main()
