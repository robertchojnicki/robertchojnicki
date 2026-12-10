---
name: grafika-readme
description: Styl i zasady techniczne grafik README profilu GitHub (panele SVG w assets/, generator narzedzia/profil.py, animacje, motyw jasny i ciemny). Czytaj przed każdą zmianą lub nową grafiką README, panelem, animacją albo kadrem z sceny 3D w tym repo.
---

# Grafika README profilu

Każda grafika w `README.md` to plik w `assets/`, wstawiany przez `<img>`. Większość rysuje generator
`narzedzia/profil.py` (sama biblioteka standardowa Pythona), a automat `.github/workflows/metryki.yml`
odświeża je codziennie. Szczegóły: `reference/github.md` (co GitHub pokazuje), `reference/animacje.md` (przepisy).

Źródło każdej reguły w nawiasie: **[styl: plik/decyzja]** to styl właściciela z repo albo z jego decyzji,
**[GitHub: nr]** to oficjalna dokumentacja (lista w `reference/github.md`), **[test: wynik]** to test na
github.com, **[propozycja]** to reguła tej sesji, ważna dopiero po akceptacji właściciela.

## 1. Styl właściciela

Klimat: Mong Kok nocą w stonowanym, formalnym wydaniu [styl: docstring `profil.py`]; od 11.12 w błękitach.

Paleta: dwie wersje przełączane z motywem GitHuba, rdzeń to dwa błękity: kobalt `#3f6fd8` i nocny
`#5b8def`. Bez innych kolorów. [styl: decyzja właściciela 11.12.2026, po porównaniu kilkunastu próbek]

| Rola | Jasna „Porcelana” | Ciemna „Atrament” |
|---|---|---|
| tło | `#fafbfd` | `#0a1628` |
| tekst | `#1a2a52` | `#f2f4f7` |
| tekst drugorzędny | `#7a86a3` | `#8e9bb3` |
| akcent (napisy sekcji, kreski, linki) | `#3f6fd8` kobalt | `#5b8def` nocne miasto |
| podłoże, kafle | `#edf1f8` | `#132340` |
| skala danych, od małej do dużej | `#dfe7f7` `#9cb6ec` `#5b8def` `#3f6fd8` | `#1c2f55` `#3f6fd8` `#5b8def` `#c8d3e6` |

Odrzucone kolory: mosiądz, żółty, ciepła biel, chabrowy `#7b8fe0`, szafir `#5a7bd8`. [ta sama decyzja]

Wdrożenie: `profil.py` ma oba motywy w słowniku `MOTYWY` (bieżący w `M`, przełącza `ustaw_motyw()`).
Linie i obrysy biorą pierwszy stopień skali (tabela nie ma osobnej roli „linia”). Test palety:
`python3 -I narzedzia/test_profil.py`. [styl: `profil.py`]

Czcionki: Newsreader (szeryf, waga ok. 600: nazwisko, nazwy sekcji i projektów, liczby) i Public Sans
(tekst, wagi 400 i 500), licencja OFL, z Google Fonts. Pliki woff2 (latin i latin-ext) i licencje
`*-OFL.txt` w `narzedzia/fonty/`, osadzone w SVG przez `font_face()` jako base64. Krój mono tylko systemowy.
[styl: decyzja właściciela 11.12.2026; `profil.py`, `font_face()`, `svg()`]

Układ [styl: `profil.py`, `README.md`]:
- Panele szerokości `W = 900`, karty projektów 300 (trzy obok siebie, `width="33%"`). Ramka `rama()`:
  `rx="8"`, gradient `#noc` (tło motywu w kafel), obrys `M.linia`.
- Sekcje bez paragrafu i numeru, sama nazwa: `Projekty`, `Aktywność`, `Rytm pracy`, `Warsztat`. Nowa sekcja:
  panel z `sekcja("Nazwa")`. [styl: decyzja właściciela 11.12.2026]
- Nagłówek: tylko tekst, wyśrodkowany: nazwisko Newsreader 48, krótka kreska w akcencie, dwa zdania w jednym
  wierszu, adres strony w akcencie. Po prawej wróci później pętla makiety 3D (po skończeniu strony 3D);
  kadr ze sceny i przypis o jego źródłach w stopce usunięte. [styl: decyzja właściciela 11.12.2026]
- Aktywność: izometryczna siatka dni z ostatnich tygodni i na każdy dzień z kontrybucjami gładki słupek
  (prostopadłościan, trzy ściany różnią się tylko jasnością; bez okien, świateł i innych
  detali „budynków”), podpisy miesięcy, krótki opis nad wykresem, pod spodem rząd czterech liczb
  (kontrybucje, dni z aktywnością, rekord dnia, najdłuższa seria). Ruch: jednorazowe wyrastanie słupków
  (`ROSNIE` w `profil.py`). Tydzień po tygodniu zostaje w Rytmie pracy (tam sumy tygodni, tu dni).
  [styl: decyzja właściciela 11.12.2026]
- Słupki aktywności: skala z wzorca #9 [styl: decyzja właściciela 11.12.2026]. Wierzch od małej do dużej
  wartości `#193c82` `#195ad2` `#1978dc` `#1996e6`, ściany boczne 84% i 70% jasności wierzchu (`SLUPKI`,
  `przyciemnij()` w `profil.py`); ta sama skala w motywie jasnym i ciemnym. To jedyny wyjątek od tabeli palety.
- SVG ma `role="img"` i `aria-label`; `<img>` w README ma pełne `alt` po polsku.
- Obrazy w README owinięte w `<a href="https://robertchojnicki.github.io">`. Gołe `<img>` GitHub sam owija
  w link do pliku SVG. [test: `gh api markdown`, 10.12.2026]
- Każdy panel ma wersję jasną i ciemną, zgodną z motywem GitHuba (sposób: § 3). [decyzja właściciela 11.12.2026]

Ton tekstów: formalny, spokojny, po polsku, krótkie zdania, bez emoji, bez długiego myślnika.
[styl: decyzja właściciela z briefu, zasady w `~/.claude/CLAUDE.md`]

Odrzucone, nie proponuj [styl: decyzje z briefu; oceny wzorców, numery w § 2]: żółty (#1, #2, #3) i mosiądz,
neony i świecenie w README (#21; neony zostają w makiecie 3D), róż, emoji, plakietki
(badges), pisany tekst, wąż z kontrybucji (#11: za mało formalny), puchary, popkultura (#19), piksele (#17),
cienkie „hipsterskie” kroje (#23), ogień i krzykliwość (#27), dane kontaktowe w README, nazwa „Mong Kok”
jako tekst na grafice.

## 2. Wzorce właściciela

Ocena 30 cudzych grafik (11.12.2026, skala 1-5). Opisujemy cechy, grafik nie kopiujemy ani nie wstawiamy do
repo. Szczegóły każdej pozycji: `reference/wzorce.md`. Źródło: `oceny.md` i `wzorce.json` w
`/Users/robert/Projekty/PORTFOLIO-MONG-KOK/reference/wzorce/` (poza gitem, obrazków nie kopiować).

Rdzeń gustu (5/5): kartografia i dane jako krajobraz.
- Miasto z commitów nocą (#9): izometryczne słupki w odcieniach niebieskiego na granacie, jednorazowe
  wyrastanie przy wczytaniu. „Ten niebieski bardzo mi się podoba.”
- Miasto w porach roku (#10): ten sam kalendarz, kolory płynnie zmieniają się przez cztery pory roku.
- Mapa GitHuba jak atlas (#15): skupiska punktów jako wyspy na granatowym morzu, nazwy krain jak na starej mapie.
- Ulice miasta jedną cienką kreską (#22): sama sieć ulic, mały podpis w rogu, jak plansza z atlasu.

Dobre (4/5), do dopasowania pod styl:
- Kontrast krojów: gruby szeryf obok wąskiej kursywy (#2, Fraunces).
- Animowany nagłówek szeryfowy, jasny tekst na granacie, płynne przejścia (#5); lepiej z pogrubionymi wersalikami.
- Kalendarz izometryczny z oszczędną kolumną liczb obok (#12).
- Rzeczowy wykres porównawczy: jeden kolor, cienka oś, bez ozdób (#14).
- Rysowana ilustracja, byle nie infantylna (#16).
- Powtarzany wzór typograficzny o mocnym rytmie (#30); retro napis (#28) podoba się, ale za mało formalny.

Do eksperymentów (3/5): kod obok złożonej strony (#6), akademicki wykres z nazwą (#7), świece giełdowe (#13).

Wnioski dla pracy: animacja tak, ale formalna i spokojna (#5, #9, #10 tak; #17, #18, #19, #21 nie).
Niebieskie tony na granacie (#9, #15, #30) stały się paletą z § 1.

## 3. Zasady techniczne GitHuba (skrót; szczegóły i stan testu w `reference/github.md`)

- Markdown traci `<script>`, `style=`, `class`, `id`; wygląd żyje w pliku SVG. [GitHub: 3]
- W SVG bez `<script>`, `on*=`, `<foreignObject>`. [GitHub: 4 „bez skryptów”; reszta: nie testowane]
- Wszystko osadzone jako `data:` (czcionki, kadry, ikony), nic z zewnętrznego URL. [styl: `profil.py`
  osadza; osadzona czcionka woff2 działa: test 11.12, Safari; zewnętrzne: nie testowane]
- Animacja: CSS `@keyframes` i SMIL wewnątrz SVG działają w README i w podglądzie pliku [test 11.12,
  Safari], choć dokumentacja pisze, że SVG nie obsługuje animacji [GitHub: 4].
- `@media (prefers-reduced-motion: reduce)` zostaje w CSS, ale na GitHubie nie zadziałał (animacje ruszały
  się przy „Redukuj ruch”) [test 11.12, Safari, krok C]. Dlatego ruch ma być spokojny sam z siebie: wolny,
  mały, bez błysków, najlepiej jednorazowy przy wczytaniu albo bardzo powolna pętla.
- Jasny/ciemny (wymagane): ZALECANE dwa pliki (`*-jasny.svg`, `*-ciemny.svg`) i dwa `<img>` z dopiskiem
  w adresie, idą za motywem GitHuba [test 11.12, Safari, pkt 7b]:
  ```html
  <img src="./assets/x-jasny.svg#gh-light-mode-only" width="100%" alt="...">
  <img src="./assets/x-ciemny.svg#gh-dark-mode-only" width="100%" alt="...">
  ```
  `<img>`, nie Markdown `![](...)`: tylko `<img>` daje `width` (7a pokazał obraz w naturalnym rozmiarze).
  ODRADZANE: `<picture>` z `prefers-color-scheme` i `@media (prefers-color-scheme)` w SVG: oba idą za
  motywem systemu, więc przy GitHubie ciemnym i systemie jasnym jasna karta stoi na ciemnej stronie
  [test 11.12, Safari, pkt 3 i 4].
- `currentColor` daje prawie czarny, nie kolor strony: kolory wpisywać wprost. [test 11.12, Safari]
- Formaty: PNG, JPG, GIF, SVG wyświetlane [GitHub: 4]; animowany GIF, WebP, APNG: nie testowane.
- Rozmiar: GitHub nie podaje limitu [GitHub: 2, 4 brak]. Dziś panel 50-240 KB, głównie czcionki.
  Pojedynczy plik poniżej ok. 1 MB. [propozycja]
- Stary obraz po zmianie: Camo, `Cache-Control`, w ostateczności `curl -X PURGE`. [GitHub: 2]
- README na profilu tylko z publicznego repo; repo zostaje prywatne z decyzji właściciela. [GitHub: 5]

## 4. Przepisy animacji

W `reference/animacje.md`: jednorazowe wyrastanie słupków (#9), puls punktu, wjazd linii, zapalanie okien,
przejazd kadru, przenikanie nagłówka (#5). Migotanie neonu odrzucone (#21).
Ruch spokojny sam z siebie, bo reduced-motion na GitHubie nie działa [test 11.12, krok C; decyzja
koordynatora i właściciela 11.12]: wolny, mały, bez błysków, najlepiej jednorazowy przy wczytaniu albo
bardzo powolna pętla. Jeden ruchomy element na panel i pełna klatka spoczynkowa: [propozycja].

## 5. Procedura pracy z grafiką [styl: `profil.py`, `metryki.yml`, `.gitignore`, zasady właściciela]

1. Gałąź i własny worktree na `origin/main` (lokalny `main` bywa za automatem: najpierw `git fetch`).
2. Zmiany w generatorze, nie ręcznie w `assets/*.svg`: automat nadpisze je z `profil.py`.
   Nowy panel = nowa funkcja w `profil.py` + wpis w słowniku `pliki` w `main()`. Po wdrożeniu dwóch motywów
   każdy panel to para `*-jasny.svg` / `*-ciemny.svg` i para `<img>` w README (§ 3).
3. Plik ręczny (np. animowany kadr z Blendera) dostaje nazwę spoza słownika `pliki`, najlepiej w osobnym
   podfolderze (np. `assets/reczne/`). Automat robi `git add assets` (zatwierdzi nowe pliki), ale nadpisuje
   tylko nazwy ze słownika. Sprawdź: `grep -n '"nazwa.svg"' narzedzia/profil.py`.
4. Podgląd bez tokenu i sieci:
   ```bash
   python3 -I narzedzia/profil.py --demo
   ```
   (albo `--kalendarz plik.json` z `gh api graphql`), potem render README jak na GitHubie:
   ```bash
   gh api markdown -f text="$(cat README.md)" -f mode=gfm -f context=robertchojnicki/robertchojnicki > podglad.html
   ```
   `podglad*.html` jest w `.gitignore`. Obejrzyj w motywie jasnym i ciemnym, raz z „Redukuj ruch”
   (Ustawienia systemowe, Dostępność, Wzrok, wyświetlacz; najszybciej przez wyszukiwarkę ustawień).
   `gh api markdown` sprawdza znaczniki, ale obrazy ładuje lokalna przeglądarka; ostatecznie decyduje github.com.
5. Po `--demo` przywróć panele z danymi (`git checkout -- 'assets/aktywnosc-*.svg' 'assets/rytm-*.svg'`), jeśli nie
   zmieniałeś ich celowo. Demo nie trafia do commita.
6. Kontrola: `ls -l assets/` (rozmiary) i brak zakazanych znaczników:
   ```bash
   grep -lE '<script|<foreignObject| on[a-z]+=' assets/*.svg
   ```
7. `metryki.yml` bez zmian, jeśli nie trzeba; push do `main` sam odświeża panele.
8. Commit, PR, recenzja według zasad właściciela; push tylko po zgodzie.

## Źródła i inspiracja

- Dokumentacja GitHuba: lista 1-5 w `reference/github.md`.
- Inspiracja przepisami (nic nie skopiowane): https://github.com/dvy1987/svg-creation (MIT).
