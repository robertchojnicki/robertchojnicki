# Profil GitHub - instrukcje dla agentów AI (Claude Code, Codex)

Mapa, nie encyklopedia. Tu jest tylko to, co dotyczy tego repozytorium.

## Czym jest projekt

README profilu na GitHubie. Składa się z paneli SVG w `assets/`, które rysuje `narzedzia/profil.py`. Automat
`.github/workflows/metryki.yml` odświeża je raz dziennie i po każdej zmianie w `main`.

## Twarde zasady

1. **Repozytorium jest publiczne**, razem z gałęziami, PR i opisami commitów. Nic prywatnego: adresów, telefonów, ścieżek
   z komputera, niepublicznych projektów ani cudzych danych. Każda wysyłka tylko po zgodzie właściciela.
2. **Paneli nie poprawiaj ręcznie.** Zmieniasz `profil.py`, bo automat i tak nadpisze plik. Obraz zrobiony ręcznie dostaje
   nazwę spoza generatora, w osobnym folderze, np. `assets/reczne/`.
3. **Teksty widoczne na profilu są po angielsku** (README, grafiki, `alt`). Kod, komentarze i commity po polsku.
4. **Każdy panel ma wersję jasną i ciemną.** W README obraz i link wokół niego mają ten sam dopisek: `#gh-light-mode-only`
   albo `#gh-dark-mode-only`. Bez dopisku w linku GitHub pokazuje obie wersje naraz.
5. **Tylko biblioteka standardowa Pythona.** Czcionki i obrazy osadzone w SVG, nic z zewnętrznych adresów. Bez `<script>`,
   `<foreignObject>` i atrybutów `on...`.
6. **Automat zostaje prosty:** domyślny token GitHuba, żadnych sekretów, akcje przypięte do konkretnego commita.
7. **Licencje:** podpis zdjęcia awatara na końcu README i pliki `*-OFL.txt` przy czcionkach zostają.

## Wygląd

- Spokojny i formalny. Kolory tylko ze słownika `MOTYWY`, jedyny wyjątek to słupki aktywności (`SLUPKI`).
- Czcionki: Newsreader (nazwisko, tytuły, liczby) i Public Sans (tekst).
- Ruch wolny i mały, najlepiej raz przy wczytaniu. GitHub nie wyłącza animacji osobom, które ograniczyły ruch w systemie.
- Nie proponuj: emoji, plakietek, neonów, żółtego i mosiądzu, danych kontaktowych.
- Wygląd zatwierdza właściciel na obrazach przed i po, w obu motywach.
- Pełny opis stylu z powodami jest w skillu `grafika-readme` na komputerze właściciela. Gdy mówi co innego niż ten plik albo
  testy, ważniejsze są ten plik i testy, a różnicę zgłoś.

## Mapa

| Miejsce | Rola |
|---|---|
| `README.md` | układ profilu: pary obrazów z linkami |
| `narzedzia/profil.py` | generator paneli, teksty i kolory |
| `narzedzia/test_profil.py` | testy paneli i README |
| `narzedzia/fonty/`, `ikony/` | czcionki i ikony osadzane w panelach |
| `assets/` | gotowe panele, wynik generatora |

## Praca i sprawdzanie

1. `git fetch`, potem gałąź `claude/<temat>` od `origin/main` we własnym katalogu `.claude/worktrees/`. Lokalny `main` bywa
   starszy, bo automat dopisuje commit prawie codziennie.
2. Najpierw test w `test_profil.py`, potem zmiana w generatorze. Nowy panel wymaga też wpisu w `panele_motywu()` i pary
   obrazów w README.
3. Podgląd bez sieci: `python3 -I narzedzia/profil.py --demo`. Wpisuje zmyślone dane, więc przed commitem przywróć panele
   z danymi: `git checkout -- 'assets/aktywnosc-*.svg' 'assets/rytm-*.svg'`.
4. Testy: `python3 -I narzedzia/test_profil.py`. Automat ich nie uruchamia, więc zrób to przed każdą wysyłką.
5. PR z obrazami przed i po. Scala właściciel. Po scaleniu poczekaj na automat i obejrzyj profil na github.com w jasnym
   i ciemnym motywie.
