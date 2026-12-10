#!/usr/bin/env python3
"""Testy paneli README (sama biblioteka standardowa).

Uruchomienie: python3 -I narzedzia/test_profil.py

Sprawdza, że każdy panel ma wersję jasną i ciemną, jest poprawnym XML-em, używa tylko kolorów
swojego motywu (paleta Porcelana/Atrament), nie ma starych kolorów ani zakazanych
znaczników, a README wstawia każdą parę z dopiskami #gh-light-mode-only / #gh-dark-mode-only, w obrazie i w linku wokół niego.
"""
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

KORZEN = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KORZEN / "narzedzia"))
import profil  # noqa: E402

PALETA = {
    "jasny": {"#fafbfd", "#1a2a52", "#7a86a3", "#3f6fd8", "#edf1f8", "#dfe7f7", "#9cb6ec", "#5b8def"},
    "ciemny": {"#0a1628", "#f2f4f7", "#8e9bb3", "#5b8def", "#132340", "#1c2f55", "#3f6fd8", "#c8d3e6"},
}
# słupki aktywności: własna skala (wierzch), ściany boczne 84% i 70% jasności wierzchu;
# ta sama w obu motywach
SLUPKI = ["#193c82", "#195ad2", "#1978dc", "#1996e6"]


def przyciemnij(kolor, f):
    return "#" + "".join(f"{round(int(kolor[i:i + 2], 16) * f):02x}" for i in (1, 3, 5))


KOLORY_SLUPKOW = {k for g in SLUPKI for k in (g, przyciemnij(g, .84), przyciemnij(g, .70))}
STARE = {"#0e1220", "#121829", "#263048", "#e8e3d8", "#8a93a8", "#c8a869", "#8fb0a4", "#93a9cc",
         "#e9c47e", "#f4e2b8", "#111626", "#171d30", "#1a2135", "#232c45", "#2f3a58", "#151b2c"}
PANELE = ["naglowek", "sekcja-projekty", "sekcja-aktywnosc", "sekcja-rytm", "sekcja-warsztat", "aktywnosc", "rytm",
          "warsztat", "stopka", "projekt-akitara", "projekt-redact", "projekt-drokmo"]
# panele wycofane (izometryczne miasto, 10.12.2026): nie mogą zostać w assets/ ani w README
WYCOFANE = ["miasto", "sekcja-miasto"]
KOLOR = re.compile(r"#[0-9a-fA-F]{6}(?![0-9a-zA-Z])|#[0-9a-fA-F]{3}(?![0-9a-zA-Z])")
POLSKIE_LITERY = re.compile(r"[ąćęłńóśźżĄĆĘŁŃÓŚŹŻ]")
POLSKIE_SLOWA = ["Projekt", "Aktywno", "Rytm pracy", "Warsztat", "kontrybuc", "tydzie", "Stopka", "stan na"]
ZAKAZANE = re.compile(r"<script|<foreignObject|\son[a-z]+=")


def kolory(svg):
    return {k.lower() for k in KOLOR.findall(svg)}


class Generator(unittest.TestCase):
    """Panele prosto z generatora (dane demo), bez zapisu na dysk."""

    @classmethod
    def setUpClass(cls):
        cls.pliki = profil.panele(profil.kalendarz_demo())

    def test_kazdy_panel_ma_obie_wersje(self):
        oczekiwane = {f"{p}-{m}.svg" for p in PANELE for m in ("jasny", "ciemny")}
        self.assertEqual(set(self.pliki), oczekiwane)

    def test_xml_kolory_i_znaczniki(self):
        for nazwa, tresc in self.pliki.items():
            with self.subTest(nazwa):
                ET.fromstring(tresc)
                motyw = "jasny" if nazwa.endswith("-jasny.svg") else "ciemny"
                uzyte = kolory(tresc)
                self.assertFalse(uzyte & STARE, f"stare kolory: {uzyte & STARE}")
                dozwolone = PALETA[motyw] | (KOLORY_SLUPKOW if nazwa.startswith("aktywnosc-") else set())
                self.assertLessEqual(uzyte, dozwolone, f"spoza palety: {uzyte - dozwolone}")
                self.assertIsNone(ZAKAZANE.search(tresc))
                self.assertIn('role="img"', tresc)

    def test_czcionki_newsreader_i_public_sans(self):
        for nazwa, tresc in self.pliki.items():
            with self.subTest(nazwa):
                self.assertIn("font-family:'PS'", tresc)
                self.assertNotRegex(tresc, r"'(FR|MR)'|Fraunces|Manrope")
                if 'class="f"' in tresc:
                    self.assertIn("font-family:'NR'", tresc)
                self.assertLess(len(tresc.encode()), 1024 * 1024)  # plik poniżej ok. 1 MB

    def test_pliki_czcionek(self):
        fonty = KORZEN / "narzedzia" / "fonty"
        oczekiwane = {f"{r}-{z}.woff2" for r in ("Newsreader", "PublicSans") for z in ("latin", "latin-ext")}
        oczekiwane |= {"Newsreader-OFL.txt", "PublicSans-OFL.txt"}
        self.assertEqual({p.name for p in fonty.iterdir() if not p.name.startswith(".")}, oczekiwane)
        for plik in fonty.glob("*.woff2"):
            self.assertEqual(plik.read_bytes()[:4], b"wOF2", plik.name)
        for plik in fonty.glob("*-OFL.txt"):
            self.assertIn("SIL OPEN FONT LICENSE", plik.read_text(encoding="utf-8").upper(), plik.name)

    def test_sekcje_bez_paragrafu(self):
        for nazwa in ("projekty", "aktywnosc", "rytm", "warsztat"):
            for m in ("jasny", "ciemny"):
                tresc = self.pliki[f"sekcja-{nazwa}-{m}.svg"]
                self.assertNotIn("§", tresc)
                self.assertNotRegex(tresc, r"Sekcja \d")

    def test_aktywnosc_slupki_3d(self):
        # izometryczna siatka dni (jak dawne miasto), słupek na każdy dzień z kontrybucjami;
        # gładkie prostopadłościany: trzy ściany w jednym kolorze, bez okien, świateł i ozdób
        kal = profil.kalendarz_demo()
        dni = [d for w in profil.okno_ulicy(kal["weeks"]) for d in w["contributionDays"]]
        for m in ("jasny", "ciemny"):
            panel = self.pliki[f"aktywnosc-{m}.svg"]
            slupki = re.findall(r'<g class="slupek"[^>]*>(.*?)</g>', panel, re.S)
            self.assertEqual(len(slupki), sum(1 for d in dni if d["contributionCount"]))
            for slupek in slupki:
                # trzy nieprzezroczyste ściany: lewa 70%, prawa 84% jasności, wierzch w kolorze skali #9
                self.assertNotIn("opacity", slupek)
                lewa, prawa, wierzch = re.findall(r'<polygon[^>]*fill="(#[0-9a-f]{6})"', slupek)
                self.assertIn(wierzch, SLUPKI)
                self.assertEqual(lewa, przyciemnij(wierzch, .70))
                self.assertEqual(prawa, przyciemnij(wierzch, .84))
            self.assertNotIn("<rect", panel.split("</defs>")[1].replace('<rect x="0.5" y="0.5"', ""))  # bez okien
            self.assertNotIn("stroke-dasharray", panel)
            self.assertNotIn("mgla", panel)
            self.assertIn("Each bar is one day", panel)
            miesiace = {profil.MIESIACE[int(d["date"][5:7]) - 1] for d in dni if d["date"][8:] <= "07"
                        and d["weekday"] == 0}
            for mies in miesiace:
                self.assertIn(f">{mies}</text>", panel)
            # ruch: najwyżej jednorazowe wyrastanie, z wyłącznikiem reduced-motion
            self.assertIn("@keyframes rosnie", panel)
            self.assertNotIn("infinite", panel)
            self.assertIn("prefers-reduced-motion", panel)

    def test_naglowek_bez_kadru(self):
        # po prawej wróci później pętla makiety 3D; na razie sam tekst
        for m in ("jasny", "ciemny"):
            naglowek = self.pliki[f"naglowek-{m}.svg"]
            self.assertNotIn("<image", naglowek)
            self.assertNotIn("duoton", naglowek)
            self.assertIn("Robert Chojnicki", naglowek)
            self.assertIn("robertchojnicki.github.io", naglowek)

    def test_stopka_bez_przypisu_kadru(self):
        for m in ("jasny", "ciemny"):
            stopka = self.pliki[f"stopka-{m}.svg"]
            for slowo in ("CSDI", "OpenStreetMap", "Kadr"):
                self.assertNotIn(slowo, stopka)
            self.assertIn("as of", stopka)

    def test_aktywnosc_liczby(self):
        kal = profil.kalendarz_demo()
        st = profil.statystyki([d for w in kal["weeks"] for d in w["contributionDays"]])
        for m in ("jasny", "ciemny"):
            panel = self.pliki[f"aktywnosc-{m}.svg"]
            for podpis in ("contributions in the last year", "active days", "best day", "days in the longest streak"):
                self.assertIn(podpis, panel)
            for wartosc in (profil.liczba(kal["totalContributions"]), str(st["aktywne"]),
                            str(st["naj"]["contributionCount"]), str(st["najseria"])):
                self.assertIn(f">{wartosc}</text>", panel)

    def test_teksty_po_angielsku(self):
        # README po angielsku (decyzja właściciela 10.12.2026): w grafikach bez polskich liter i słów
        for nazwa, tresc in self.pliki.items():
            with self.subTest(nazwa):
                widoczne = re.sub(r"<style>.*?</style>", "", tresc, flags=re.S)
                widoczne = re.sub(r'href="data:[^"]*"', "", widoczne)
                self.assertIsNone(POLSKIE_LITERY.search(widoczne), POLSKIE_LITERY.search(widoczne))
                for slowo in POLSKIE_SLOWA:
                    self.assertNotIn(slowo, widoczne)
                self.assertNotIn("\u2014", widoczne)  # bez długiego myślnika
        for nazwa, oczekiwana in (("projekty", "Projects"), ("aktywnosc", "Activity"), ("rytm", "Work rhythm"),
                                  ("warsztat", "Toolkit")):
            self.assertIn(f">{oczekiwana}</text>", self.pliki[f"sekcja-{nazwa}-jasny.svg"])
            self.assertIn(oczekiwana, profil.SZEROKOSC_SEKCJI)  # równy odstęp nazwy od linii
        self.assertIn("4th-year law student. I build tools with AI.", self.pliki["naglowek-ciemny.svg"])

    def test_etykieta_jezyka(self):
        # aplikacje po polsku mają krótką etykietę; włącza ją pole "po_polsku" w PROJEKTY
        for p in profil.PROJEKTY:
            for m in ("jasny", "ciemny"):
                karta = self.pliki[f"projekt-{p['id']}-{m}.svg"]
                if p["po_polsku"]:
                    self.assertIn(">Polish-language app</text>", karta)
                else:
                    self.assertNotIn("Polish-language", karta)
        po_polsku = {p["id"] for p in profil.PROJEKTY if p["po_polsku"]}
        self.assertEqual(po_polsku, {"redact", "drokmo"})
        self.assertNotIn("akitara", po_polsku)

    def test_tlo_motywu(self):
        self.assertIn('stop-color="#fafbfd"', self.pliki["naglowek-jasny.svg"])
        self.assertIn('stop-color="#0a1628"', self.pliki["naglowek-ciemny.svg"])


class Repozytorium(unittest.TestCase):
    """Pliki w assets/ i README, tak jak trafią na GitHuba."""

    def test_pliki_w_assets(self):
        for p in PANELE:
            for m in ("jasny", "ciemny"):
                plik = KORZEN / "assets" / f"{p}-{m}.svg"
                with self.subTest(plik.name):
                    tresc = plik.read_text(encoding="utf-8")
                    ET.fromstring(tresc)
                    dozwolone = PALETA[m] | (KOLORY_SLUPKOW if p == "aktywnosc" else set())
                    self.assertLessEqual(kolory(tresc), dozwolone)
                    self.assertIsNone(ZAKAZANE.search(tresc))
                    widoczne = re.sub(r"<style>.*?</style>", "", tresc, flags=re.S)
                    self.assertIsNone(POLSKIE_LITERY.search(widoczne))  # panele po angielsku

    def test_brak_starych_plikow(self):
        for p in PANELE + WYCOFANE:
            self.assertFalse((KORZEN / "assets" / f"{p}.svg").exists(), p)
        for p in WYCOFANE:
            self.assertEqual(list((KORZEN / "assets").glob(f"{p}-*.svg")), [], p)

    def test_readme_pary_z_dopiskami(self):
        readme = (KORZEN / "README.md").read_text(encoding="utf-8")
        for p in PANELE:
            with self.subTest(p):
                for m, tryb in (("jasny", "light"), ("ciemny", "dark")):
                    znacznik = re.search(rf'<img src="\./assets/{p}-{m}\.svg#gh-{tryb}-mode-only"([^>]*)>', readme)
                    self.assertIsNotNone(znacznik, f"{p}-{m}")
                    self.assertRegex(znacznik.group(1), r'width="\d+%"')
                    self.assertRegex(znacznik.group(1), r'alt="[^"]{3,}"')
        self.assertNotRegex(readme, r'assets/[a-z-]+(?<!-jasny)(?<!-ciemny)\.svg')
        for p in WYCOFANE:
            self.assertNotIn(f"assets/{p}-", readme)
        for img in re.findall(r"<img[^>]*>", readme):
            self.assertIn("#gh-", img)
        self.assertNotIn("\u2014", readme)
        self.assertNotIn("§", readme)  # bez długiego myślnika


    def test_readme_link_z_tym_samym_dopiskiem(self):
        # GitHub chowa wersję innego motywu przez CSS [href$="#gh-dark-mode-only"], czyli po adresie LINKU
        # wokół obrazu. Własny link bez dopisku (np. do strony) blokuje chowanie: widać obie wersję naraz.
        readme = (KORZEN / "README.md").read_text(encoding="utf-8")
        obrazy = re.findall(r"<img[^>]*>", readme)
        w_linkach = re.findall(r'<a href="[^"]*#gh-(light|dark)-mode-only"><img src="[^"]*#gh-(light|dark)-mode-only"', readme)
        self.assertEqual(len(w_linkach), len(obrazy))
        for link, obraz in w_linkach:
            self.assertEqual(link, obraz)

    def test_readme_po_angielsku(self):
        readme = (KORZEN / "README.md").read_text(encoding="utf-8")
        self.assertIsNone(POLSKIE_LITERY.search(readme), POLSKIE_LITERY.search(readme))
        for alt in re.findall(r'alt="([^"]*)"', readme):
            for slowo in POLSKIE_SLOWA:
                self.assertNotIn(slowo, alt)

    def test_readme_podpis_zdjecia_awatara(self):
        # Awatar to rysunek na podstawie zdjęcia na licencji CC BY 4.0: autorka, licencja i źródło muszą być w README.
        readme = (KORZEN / "README.md").read_text(encoding="utf-8")
        for fragment in ("Tessa Bury", "CC BY 4.0", "creativecommons.org/licenses/by/4.0",
                         "commons.wikimedia.org/wiki/File:Tian_Tan_Buddha_Front_View.jpg",
                         "Profile picture: drawing based on the photo"):
            self.assertIn(fragment, readme)


if __name__ == "__main__":
    unittest.main()
