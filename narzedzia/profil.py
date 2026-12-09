#!/usr/bin/env python3
"""Generator paneli README profilu: nocne skrzyżowanie w Mong Kok.

Rysuje pliki SVG do folderu assets/:
  naglowek.svg            neonowy szyld z nazwiskiem, deszcz, pionowy szyld MONG KOK
  sekcja-*.svg            paski z tytułem sekcji
  projekt-*.svg           karty projektów w stylu szyldów sklepowych
  miasto.svg              izometryczne miasto: jeden budynek na każdy dzień roku (commity)
  stopka.svg              zamknięcie

Dane: kalendarz kontrybucji z GitHub GraphQL. Token czyta ze zmiennej GITHUB_TOKEN
(w automacie wystarczy domyślny token Actions). Bez tokenu albo z --demo rysuje miasto z danych przykładowych.
Tylko biblioteka standardowa Pythona.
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
W = 900  # szerokość wszystkich paneli

# Paleta skrzyżowania (ta sama co na stronie 3D)
TLO = "#0b0716"
TLO2 = "#150b26"
LINIA = "#2a1d45"
TEKST = "#d9d3ea"
SZARY = "#8f88a8"
ROZ = "#ff4f8b"
CYJAN = "#7fe3ff"
BURSZTYN = "#ffb547"
ZIELEN = "#3dff8a"
FIOLET = "#c38bff"

PROJEKTY = [
    {
        "id": "fabryka",
        "nazwa": "FABRYKA FILMÓW",
        "kolor": ROZ,
        "ikona": "ikony/fabryka.svg",
        "opis": ["Krótkie animowane filmy na Shorts,", "Reels i TikToka. Skrypt i animację", "robi AI, każdy film ogląda człowiek."],
        "tagi": "Remotion · TypeScript · AI",
    },
    {
        "id": "redact",
        "nazwa": "REDACT",
        "kolor": ZIELEN,
        "ikona": "ikony/redact.png",
        "opis": ["Zamienia dane osobowe w polskich", "pismach prawniczych na pseudonimy,", "zanim tekst trafi do AI. Lokalnie."],
        "tagi": "Python · macOS · lokalnie",
    },
    {
        "id": "drokmo",
        "nazwa": "DROKMO",
        "kolor": CYJAN,
        "ikona": "ikony/drokmo.png",
        "opis": ["Muu: mały wokselowy asystent,", "który mieszka na pulpicie macOS", "i pomaga w codziennej pracy."],
        "tagi": "Swift · Python · macOS",
    },
]


# ---------- wspólne kawałki SVG ----------

def font_face():
    """Manrope (licencja OFL) osadzony w SVG, bo obrazki na GitHubie nie pobierają fontów z sieci."""
    css = []
    for plik, zakres in [
        ("Manrope-latin.woff2", "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215"),
        ("Manrope-latin-ext.woff2", "U+0100-024F,U+0259,U+1E00-1EFF,U+20A0-20AB,U+20AD-20CF,U+2C60-2C7F,U+A720-A7FF"),
    ]:
        dane = base64.b64encode((KORZEN / "narzedzia" / "fonty" / plik).read_bytes()).decode()
        css.append(
            "@font-face{font-family:'MK';font-weight:200 800;"
            f"src:url(data:font/woff2;base64,{dane}) format('woff2');unicode-range:{zakres};}}"
        )
    return "".join(css)


MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
SANS = "'MK',-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"


def svg(h, tresc, czcionka=True, opis=""):
    style = (font_face() if czcionka else "") + f"""
      .s{{font-family:{SANS}}} .m{{font-family:{MONO}}}
      @keyframes migot{{0%,18%,22%,25%,53%,57%,100%{{opacity:1}}20%,24%,55%{{opacity:.25}}}}
      @keyframes puls{{0%,100%{{opacity:1}}50%{{opacity:.45}}}}
      @keyframes deszcz{{from{{transform:translate(0,-120px)}}to{{transform:translate(-40px,{h}px)}}}}
      .migot{{animation:migot 6s infinite}} .puls{{animation:puls 2.4s ease-in-out infinite}}
      @media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
    """
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="{escape(opis)}">
<style>{style}</style>
<defs>
  <filter id="poswiata" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <filter id="poswiataMala" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <filter id="mgla" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="40"/></filter>
  <linearGradient id="noc" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{TLO}"/><stop offset="1" stop-color="{TLO2}"/></linearGradient>
</defs>
{tresc}
</svg>
"""


def neon(x, y, tekst, kolor, rozmiar, waga=800, anchor="start", klasa="s", odstep=0.06, rdzen="#fff4f8", extra=""):
    """Napis jak rurka neonowa: kolorowa poświata + jasny rdzeń."""
    t = escape(tekst)
    wspolne = f'x="{x}" y="{y}" class="{klasa}" font-size="{rozmiar}" font-weight="{waga}" text-anchor="{anchor}" letter-spacing="{odstep}em"'
    return (
        f'<g {extra}><text {wspolne} fill="none" stroke="{kolor}" stroke-width="{max(1.5, rozmiar / 14):.1f}" filter="url(#poswiata)" opacity=".9">{t}</text>'
        f'<text {wspolne} fill="{rdzen}" stroke="{kolor}" stroke-width=".6">{t}</text></g>'
    )


def deszcz(h, ile=70, ziarno=7):
    r = random.Random(ziarno)
    kreski = []
    for _ in range(ile):
        x = r.uniform(0, W + 60)
        y = r.uniform(-40, h)
        dl = r.uniform(10, 22)
        czas = r.uniform(0.9, 1.6)
        opoz = -r.uniform(0, 2)
        kreski.append(
            f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x - dl * 0.3:.0f}" y2="{y + dl:.0f}" stroke="{CYJAN}" stroke-opacity="{r.uniform(.12, .3):.2f}" stroke-width="1" '
            f'style="animation:deszcz {czas:.2f}s linear {opoz:.2f}s infinite"/>'
        )
    return "<g>" + "".join(kreski) + "</g>"


def rama(h, kolor=LINIA):
    return f'<rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="10" fill="url(#noc)" stroke="{kolor}"/>'


def osadz_obraz(sciezka):
    p = KORZEN / sciezka
    typ = "image/svg+xml" if p.suffix == ".svg" else "image/png"
    return f"data:{typ};base64,{base64.b64encode(p.read_bytes()).decode()}"


# ---------- panele ----------

def naglowek():
    h = 330
    t = [rama(h)]
    # różowa i cyjanowa mgła od szyldów
    t.append(f'<ellipse cx="330" cy="150" rx="260" ry="80" fill="{ROZ}" opacity=".16" filter="url(#mgla)"/>')
    t.append(f'<ellipse cx="800" cy="170" rx="90" ry="130" fill="{CYJAN}" opacity=".12" filter="url(#mgla)"/>')
    t.append(deszcz(h))

    # Tabliczka ulicy w stylu Hongkongu
    t.append(
        f'<g transform="translate(44 40)"><rect width="250" height="30" rx="3" fill="#f4f1e8"/>'
        f'<rect x="3" y="3" width="244" height="24" rx="2" fill="none" stroke="#1d1d1d" stroke-width="1"/>'
        f'<text x="125" y="20" text-anchor="middle" class="s" font-size="12.5" font-weight="700" fill="#1d1d1d" letter-spacing=".08em">CHANGSHA ST × PORTLAND ST</text></g>'
    )
    t.append(f'<text x="306" y="60" class="m" font-size="12" fill="{SZARY}">Mong Kok, Hongkong · 22:47 · pada</text>')

    # Główny szyld z nazwiskiem
    t.append(f'<rect x="40" y="96" width="640" height="118" rx="14" fill="#12081f" stroke="{ROZ}" stroke-width="2.5" filter="url(#poswiataMala)"/>')
    t.append(f'<rect x="50" y="106" width="620" height="98" rx="9" fill="none" stroke="{ROZ}" stroke-opacity=".35"/>')
    t.append(neon(342, 167, "ROBERT", ROZ, 46, anchor="end", odstep=0.07))
    t.append(neon(360, 167, "CHOJNICKI", ROZ, 46, anchor="start", odstep=0.07, extra='class="migot"'))
    # wsporniki szyldu
    for x in (110, 610):
        t.append(f'<line x1="{x}" y1="96" x2="{x}" y2="78" stroke="#3a2d55" stroke-width="3"/>')

    # Podpisy jak mniejsze szyldy
    t.append(f'<text x="44" y="252" class="s" font-size="17" font-weight="600" fill="{TEKST}">Buduję z AI rzeczy, których sam potrzebuję:</text>')
    t.append(f'<text x="44" y="278" class="s" font-size="17" font-weight="600" fill="{TEKST}">fabrykę filmów, narzędzie do pism i asystenta na pulpit.</text>')
    t.append(f'<g class="puls"><circle cx="50" cy="303" r="4" fill="{ZIELEN}" filter="url(#poswiataMala)"/>'
             f'<text x="62" y="307" class="m" font-size="12" fill="{ZIELEN}">OTWARTE</text></g>')
    t.append(f'<text x="128" y="307" class="m" font-size="12" fill="{SZARY}">wejście: {STRONA.replace("https://", "")}</text>')

    # Pionowy szyld MONG KOK na wysięgniku
    sx, sy = 770, 42
    t.append(f'<line x1="{W - 20}" y1="{sy + 8}" x2="{sx + 30}" y2="{sy + 8}" stroke="#3a2d55" stroke-width="4"/>')
    t.append(f'<line x1="{W - 20}" y1="{sy + 70}" x2="{sx + 50}" y2="{sy + 10}" stroke="#3a2d55" stroke-width="2"/>')
    t.append(f'<rect x="{sx}" y="{sy + 16}" width="60" height="252" rx="8" fill="#0d1622" stroke="{CYJAN}" stroke-width="2.5" filter="url(#poswiataMala)"/>')
    for i, lit in enumerate("MONGKOK"):
        y = sy + 50 + i * 33 + (8 if i >= 4 else 0)
        t.append(neon(sx + 30, y, lit, CYJAN, 25, anchor="middle", odstep=0, rdzen="#f0fdff",
                      extra='class="migot" style="animation-delay:-2s"' if i == 5 else ""))
    t.append(f'<line x1="{sx + 14}" y1="{sy + 158}" x2="{sx + 46}" y2="{sy + 158}" stroke="{CYJAN}" stroke-opacity=".5"/>')
    # mały bursztynowy szyld obok
    t.append(f'<rect x="700" y="236" width="56" height="60" rx="6" fill="#1d1206" stroke="{BURSZTYN}" stroke-width="2" filter="url(#poswiataMala)"/>')
    t.append(neon(728, 262, "24", BURSZTYN, 20, anchor="middle", odstep=0, rdzen="#fff3df"))
    t.append(neon(728, 284, "H", BURSZTYN, 16, anchor="middle", odstep=0, rdzen="#fff3df"))
    return svg(h, "\n".join(t), opis="Neonowy szyld ROBERT CHOJNICKI na skrzyżowaniu Changsha St i Portland St w Mong Kok, nocą w deszczu.")


def sekcja(nazwa, podpis, kolor, numer):
    h = 74
    t = [
        f'<rect x="0" y="0" width="{W}" height="{h}" fill="{TLO}"/>',
        f'<rect x="30" y="18" width="{24 + len(nazwa) * 15.5:.0f}" height="38" rx="8" fill="#12081f" stroke="{kolor}" stroke-width="2" filter="url(#poswiataMala)"/>',
        neon(42, 45, nazwa.upper(), kolor, 20, odstep=0.12),
        f'<line x1="{60 + len(nazwa) * 15.5:.0f}" y1="37" x2="{W - 110}" y2="37" stroke="{LINIA}" stroke-width="1.5" stroke-dasharray="2 6"/>',
        f'<text x="{W - 30}" y="42" text-anchor="end" class="m" font-size="12" fill="{SZARY}">{escape(podpis)} · {numer:02d}</text>',
    ]
    return svg(h, "\n".join(t), opis=f"Sekcja: {nazwa}")


def karta(p):
    w, h = 300, 236
    k = p["kolor"]
    linie = "".join(
        f'<text x="24" y="{150 + i * 18}" class="s" font-size="12.5" font-weight="500" fill="{TEKST}">{escape(l)}</text>'
        for i, l in enumerate(p["opis"])
    )
    tresc = f"""
<rect x="4" y="4" width="{w - 8}" height="{h - 8}" rx="12" fill="#10081c" stroke="{k}" stroke-width="2" filter="url(#poswiataMala)"/>
<rect x="11" y="11" width="{w - 22}" height="{h - 22}" rx="8" fill="none" stroke="{k}" stroke-opacity=".25"/>
<ellipse cx="66" cy="70" rx="60" ry="40" fill="{k}" opacity=".18" filter="url(#mgla)"/>
<image x="24" y="28" width="76" height="76" href="{osadz_obraz(p['ikona'])}"/>
{neon(114, 62, p['nazwa'], k, 15.5 if len(p['nazwa']) > 10 else 23, odstep=0.04)}
<text x="115" y="88" class="m" font-size="10.5" fill="{k}" fill-opacity=".85">{escape(p['tagi'])}</text>
<line x1="24" y1="122" x2="{w - 24}" y2="122" stroke="{k}" stroke-opacity=".3" stroke-dasharray="3 5"/>
{linie}
<text x="{w - 24}" y="{h - 22}" text-anchor="end" class="m" font-size="10" fill="{SZARY}">repo prywatne · opis na stronie →</text>
"""
    # karta ma własną szerokość, więc nie używa svg()
    return (
        svg(h, tresc, opis=f"Projekt {p['nazwa']}: " + " ".join(p["opis"]))
        .replace(f'width="{W}" height="{h}" viewBox="0 0 {W} {h}"', f'width="{w}" height="{h}" viewBox="0 0 {w} {h}"', 1)
    )


# ---------- miasto z kontrybucji ----------

def pobierz_kalendarz():
    if "--kalendarz" in sys.argv:  # podgląd lokalny: JSON z `gh api graphql`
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
    kal = dane["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return kal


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
    # bieżąca seria: dzisiejszy pusty dzień jeszcze jej nie przerywa
    obecna = 0
    for i, d in enumerate(reversed(dni)):
        if d["contributionCount"] > 0:
            obecna += 1
        elif i == 0:
            continue
        else:
            break
    return {"aktywne": len(aktywne), "naj": naj, "najseria": najseria, "obecna": obecna}


MIESIACE = ["sty", "lut", "mar", "kwi", "maj", "cze", "lip", "sie", "wrz", "paź", "lis", "gru"]


def miasto(kal):
    h = 470
    wszystkie = kal["weeks"]
    dni = [d for w in wszystkie for d in w["contributionDays"]]
    st = statystyki(dni)
    # konto jest młode: ulica zaczyna się 2 tygodnie przed pierwszą pracą, ale ma co najmniej 12 tygodni
    # pojedyncze stare commity sprzed dłuższej przerwy (ponad 6 pustych tygodni) nie rozciągają ulicy
    aktywny = [any(d["contributionCount"] for d in w["contributionDays"]) for w in wszystkie]
    pierwszy, przerwa = len(wszystkie) - 1, 0
    for i in range(len(wszystkie) - 1, -1, -1):
        if aktywny[i]:
            pierwszy, przerwa = i, 0
        else:
            przerwa += 1
            if przerwa > 6 and pierwszy < len(wszystkie) - 1:
                break
    od = max(0, min(pierwszy - 2, len(wszystkie) - 12))
    tygodnie = wszystkie[od:]
    maks = max(1, st["naj"]["contributionCount"])

    # rzut izometryczny: tydzień w prawo w dół, dzień tygodnia w lewo w dół
    n = len(tygodnie)
    a = min(24.0, 560 / (n + 9))  # pół szerokości kafla
    b = a * 0.5
    x0 = 330 - ((n + 1.5) - 9) * a / 2  # środek płyty ulicy w lewej części panelu
    y0 = 305 - (n + 7) * b / 2

    def iso(tx, ty):
        return x0 + (tx - ty) * a, y0 + (tx + ty) * b

    r = random.Random(11)
    t = [rama(h)]
    t.append(f'<ellipse cx="420" cy="300" rx="360" ry="120" fill="{ROZ}" opacity=".10" filter="url(#mgla)"/>')
    t.append(f'<ellipse cx="700" cy="210" rx="150" ry="90" fill="{CYJAN}" opacity=".07" filter="url(#mgla)"/>')

    n_tyg = len(tygodnie)
    # płyta ulicy
    p1, p2, p3, p4 = iso(-1, -1), iso(n_tyg + 0.5, -1), iso(n_tyg + 0.5, 8), iso(-1, 8)
    t.append(f'<polygon points="{p1[0]},{p1[1]} {p2[0]},{p2[1]} {p3[0]},{p3[1]} {p4[0]},{p4[1]}" fill="#120a20" stroke="{LINIA}"/>')
    # jezdnia między niedzielą a resztą tygodnia + przejście
    q1, q2 = iso(-1, 7.15), iso(n_tyg + 0.5, 7.15)
    t.append(f'<line x1="{q1[0]}" y1="{q1[1]}" x2="{q2[0]}" y2="{q2[1]}" stroke="{BURSZTYN}" stroke-opacity=".35" stroke-dasharray="6 8"/>')

    budynki = []
    for tx, w in enumerate(tygodnie):
        for d in w["contributionDays"]:
            ty = d["weekday"]
            n = d["contributionCount"]
            budynki.append((tx + ty, tx, ty, n, d["date"]))
    budynki.sort()

    szyldy_dla = {d["date"] for d in sorted(dni, key=lambda d: -d["contributionCount"])[:6] if d["contributionCount"] > 0}
    kolory_szyldow = [ROZ, CYJAN, BURSZTYN, ZIELEN, FIOLET, ROZ]
    nr_szyldu = 0

    for _, tx, ty, n, data in budynki:
        cx, cy = iso(tx + 0.5, ty + 0.5)
        sz = a * 0.86
        if n == 0:
            t.append(f'<polygon points="{cx},{cy - b * .86} {cx + sz},{cy} {cx},{cy + b * .86} {cx - sz},{cy}" fill="#1a1030"/>')
            continue
        wys = 4 + 170 * math.sqrt(n / maks)
        top = [(cx, cy - b * .86 - wys), (cx + sz, cy - wys), (cx, cy + b * .86 - wys), (cx - sz, cy - wys)]
        lewa = [(cx - sz, cy - wys), (cx, cy + b * .86 - wys), (cx, cy + b * .86), (cx - sz, cy)]
        prawa = [(cx, cy + b * .86 - wys), (cx + sz, cy - wys), (cx + sz, cy), (cx, cy + b * .86)]
        pts = lambda ps: " ".join(f"{x:.1f},{y:.1f}" for x, y in ps)
        jasnosc = 0.35 + 0.65 * (n / maks) ** 0.5
        t.append(f'<polygon points="{pts(lewa)}" fill="#21153a"/>')
        t.append(f'<polygon points="{pts(prawa)}" fill="#2d1d4d"/>')
        t.append(f'<polygon points="{pts(top)}" fill="#3b2763"/>')
        # okna: zapalone na bursztynowo, różowo albo cyjanowo
        pietra = int(wys // 6)
        kolumny = max(2, int(sz // 3.2))
        for pz in range(pietra):
            for strona, x_od, kier in (("l", cx - sz, 1), ("p", cx, 1)):
                for kol in range(kolumny):
                    if r.random() > 0.38 * jasnosc + 0.12:
                        continue
                    kolor = r.choice([BURSZTYN, BURSZTYN, "#ffe3a8", ROZ, CYJAN])
                    ox = x_od + 1.6 + kol * (sz - 3.2) / max(1, kolumny - 1) * 0.9
                    nachyl = (b * .86 / sz) * (ox - x_od + 0.6) * (1 if strona == "l" else -1)
                    oy = (cy if strona == "l" else cy + b * .86) - 4 - pz * 6 + nachyl - (0 if strona == "l" else 0)
                    t.append(f'<rect x="{ox:.1f}" y="{oy:.1f}" width="1.6" height="2.4" fill="{kolor}" opacity="{0.55 + 0.45 * r.random():.2f}"/>')
        # neonowy szyld na najbardziej pracowitych dniach
        if data in szyldy_dla:
            k = kolory_szyldow[nr_szyldu % len(kolory_szyldow)]
            nr_szyldu += 1
            sx, sy = cx - sz - 4, cy - wys * 0.55
            t.append(f'<line x1="{cx - sz}" y1="{sy}" x2="{sx}" y2="{sy}" stroke="#3a2d55" stroke-width="1.2"/>')
            t.append(f'<rect x="{sx - 6}" y="{sy - 20}" width="7" height="38" rx="2" fill="{k}" filter="url(#poswiataMala)" class="{"migot" if nr_szyldu == 2 else ""}"/>')

    # podpisy miesięcy wzdłuż ulicy
    ostatni = None
    for tx, w in enumerate(tygodnie):
        d0 = dt.date.fromisoformat(w["contributionDays"][0]["date"])
        if d0.month != ostatni and d0.day <= 7:
            ostatni = d0.month
            x, y = iso(tx, 8.4)
            t.append(f'<text x="{x:.0f}" y="{y + 10:.0f}" class="m" font-size="9.5" fill="{SZARY}" transform="rotate(26.6 {x:.0f} {y + 10:.0f})">{MIESIACE[d0.month - 1]}</text>')

    # statystyki jak szyldy na ścianie
    naj = st["naj"]
    data_naj = dt.date.fromisoformat(naj["date"])
    wiersze = [
        (f'{kal["totalContributions"]:,}'.replace(",", " "), "kontrybucji w ostatnim roku", ROZ),
        (str(st["aktywne"]), "dni ze światłem w oknie", BURSZTYN),
        (f'{naj["contributionCount"]}', f"najwyższy budynek · {data_naj.day} {MIESIACE[data_naj.month - 1]}", CYJAN),
        (f'{st["najseria"]} dni', "najdłuższa seria", ZIELEN),
    ]
    for i, (liczba, podpis, k) in enumerate(wiersze):
        y = 70 + i * 62
        t.append(neon(W - 40, y, liczba, k, 30, anchor="end", odstep=0.02))
        t.append(f'<text x="{W - 40}" y="{y + 20}" text-anchor="end" class="m" font-size="11" fill="{SZARY}">{escape(podpis)}</text>')

    t.append(f'<text x="34" y="44" class="s" font-size="15" font-weight="700" fill="{TEKST}">Jeden budynek na każdy dzień. Im więcej pracy, tym wyżej.</text>')
    t.append(f'<text x="34" y="64" class="m" font-size="11" fill="{SZARY}">neony wiszą na sześciu najbardziej pracowitych dniach</text>')
    t.append(f'<text x="34" y="80" class="m" font-size="11" fill="{SZARY}">ulica: ostatnie {len(tygodnie)} tygodni · liczby: cały rok</text>')
    t.append(f'<text x="34" y="{h - 20}" class="m" font-size="10" fill="{SZARY}">aktualizacja: {dt.date.today().isoformat()}</text>')
    return svg(h, "\n".join(t), opis=f"Miasto z kontrybucji: {kal['totalContributions']} kontrybucji w ostatnim roku, {st['aktywne']} aktywnych dni, najdłuższa seria {st['najseria']} dni.")


def stopka():
    h = 120
    t = [rama(h)]
    # roleta sklepu do połowy opuszczona
    for i in range(6):
        t.append(f'<line x1="30" y1="{22 + i * 8}" x2="{W - 30}" y2="{22 + i * 8}" stroke="#2a1d45" stroke-width="3"/>')
    t.append(neon(W / 2, 92, "DO ZOBACZENIA NA SKRZYŻOWANIU", ROZ, 22, anchor="middle", odstep=0.1, extra='class="migot" style="animation-delay:-3s"'))
    return svg(h, "\n".join(t), opis="Do zobaczenia na skrzyżowaniu.")


def main():
    ASSETS.mkdir(exist_ok=True)
    kal = pobierz_kalendarz() or kalendarz_demo()
    pliki = {
        "naglowek.svg": naglowek(),
        "sekcja-projekty.svg": sekcja("projekty", "szyldy na Portland St", ROZ, 1),
        "sekcja-miasto.svg": sekcja("miasto", "rok pracy w budynkach", CYJAN, 2),
        "sekcja-statystyki.svg": sekcja("statystyki", "języki i godziny pracy", BURSZTYN, 3),
        "miasto.svg": miasto(kal),
        "stopka.svg": stopka(),
    }
    for p in PROJEKTY:
        pliki[f"projekt-{p['id']}.svg"] = karta(p)
    for nazwa, tresc in pliki.items():
        (ASSETS / nazwa).write_text(tresc, encoding="utf-8")
        print(f"{nazwa}: {len(tresc) // 1024} KB")


if __name__ == "__main__":
    main()
