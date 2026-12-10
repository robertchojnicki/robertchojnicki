# Co GitHub pokazuje w README: zasady, źródła, test

Oznaczenia: **[dok]** oficjalna dokumentacja GitHuba (numer źródła na dole), **[test 11.12]** test na
github.com z 11.12.2026 (tabela niżej), **[gh api]** sprawdzone przez `gh api markdown` 10.12.2026,
**[przegl.]** zachowanie przeglądarek według standardów, niepotwierdzone testem, **do sprawdzenia** brak dowodu.

## Jak GitHub podaje obraz

- Obraz z repo wstawiamy linkiem względnym (`./assets/x.svg`); GitHub przepisuje go na właściwą gałąź. **[dok]** 1
- Obrazy przechodzą przez proxy Camo (adres `*.githubusercontent.com`). Dokumentacja nie rozróżnia obrazów
  z repo i zewnętrznych. **[dok]** 2
- Sanityzacja Markdownu usuwa `<script>`, style inline (`style=`), atrybuty `class` i `id`. **[dok]** 3
  Dlatego wygląd żyje w pliku SVG, nie w README.
- `width`, `alt`, `href`, `<picture>`/`<source>` i dopiski `#gh-*-mode-only` w adresie przechodzą;
  `<picture>` GitHub owija w `<themed-picture>`, gołe `<img>` w link do samego pliku. **[gh api]**

## Motyw jasny i ciemny

- ZALECANE: dwa pliki i `<img src="x-jasny.svg#gh-light-mode-only" width="100%">` +
  `<img src="x-ciemny.svg#gh-dark-mode-only" width="100%">`. Idzie za motywem GitHuba. **[test 11.12]** 7b
  Ta sama składnia w Markdown `![](...)` też działa, ale bez `width` (obraz w naturalnym rozmiarze). 7a
- ODRADZANE: `<picture>` z `prefers-color-scheme` oraz `@media (prefers-color-scheme)` wewnątrz SVG.
  Oba idą za motywem systemu, nie GitHuba. **[test 11.12]** 3, 4. `<picture>` sam w sobie jest
  obsługiwany. **[dok]** 1
- `currentColor` w SVG przez `<img>` daje prawie czarny, nie kolor strony. **[test 11.12]** 4

## SVG

- Animacja CSS `@keyframes` i SMIL `<animate>` działają w README i w podglądzie pliku. **[test 11.12]** 1, 2, 6
  Dokumentacja pisze, że SVG nie obsługują animacji **[dok]** 4; test temu przeczy (Safari).
- `@media (prefers-reduced-motion: reduce)` w SVG przez `<img>` NIE zadziałał: przy włączonym „Redukuj ruch”
  animacje dalej się ruszały. **[test 11.12]** krok C. Zostawiamy go w kodzie (nic nie kosztuje), ale nie
  polegamy na nim: animacje muszą być spokojne same z siebie.
- Osadzona czcionka woff2 w `@font-face` (base64) działa, polskie znaki i § poprawne. **[test 11.12]** 5
- Obraz w `<img>` nie wykonuje skryptów ani nie pobiera zasobów z zewnątrz. **[przegl.]** Stąd osadzanie
  wszystkiego jako `data:`. GitHub: SVG bez skryptów inline. **[dok]** 4
- Firefox może nie pokazać SVG na GitHubie. **[dok]** 4 Nie testowane.
- `role="img"` + `aria-label`/`<title>` w SVG i `alt` w README: dostępność. **[przegl.]** (WAI-ARIA)

## Raster

- PNG, JPG, GIF, PSD, SVG to formaty, które GitHub wyświetla. **[dok]** 4 Animowany GIF, WebP, APNG:
  **do sprawdzenia** przy pierwszym użyciu.

## Rozmiar i pamięć podręczna

- Limitu rozmiaru obrazu w README ani w Camo dokumentacja nie podaje. **[dok]** (brak) Nasza zasada
  [propozycja]: plik poniżej ok. 1 MB, bo każdy panel ładuje się osobno.
- Camo trzyma kopię; przy starym obrazie sprawdza się `Cache-Control` źródła, a w ostateczności
  `curl -X PURGE <adres Camo>`, „bardzo oszczędnie”. **[dok]** 2 Czy nowy commit wystarcza: **do sprawdzenia**.

## Profil

- README pokazuje się na profilu tylko z publicznego repo o nazwie loginu, z `README.md` w korzeniu. **[dok]** 5
  Repo profilu jest dziś prywatne z decyzji właściciela; test robiony w widoku repo na github.com.

## Wyniki testu na github.com (11.12.2026)

Safari, macOS 26, zrzuty właściciela sprawdzone przez koordynatora. Pliki testowe (`TEST-GRAFIKI.md`,
`assets/test/`) były na gałęzi `claude/skill-grafika-readme-3853ee` i zostały usunięte po teście.
Krok A: GitHub i macOS oba jasne. Krok B: GitHub „Single theme: Dark”, macOS jasny. Krok C: macOS
„Redukuj ruch” włączone (Ustawienia systemowe, Dostępność, Wzrok, wyświetlacz), strona odświeżona.
Chrome i Firefox: nie testowane.

| Nr | Co | Wynik | Wniosek |
|---|---|---|---|
| 1 | CSS `@keyframes` w `<img>` | A i B: działa (przenikanie) | animacja CSS w README działa |
| 1, 2 | `prefers-reduced-motion` | C: animacje dalej się ruszają | nie polegać |
| 2 | SMIL w `<img>` | A i B: działa (linia, słupki) | SMIL w README działa |
| 3 | `<picture>` + `prefers-color-scheme` | B: jasny obraz | za systemem: odradzane |
| 4 | `@media (prefers-color-scheme)` w SVG | B: jasny obraz | za systemem: odradzane |
| 4 | `currentColor` | B: prawie czarny | kolory wpisywać wprost |
| 5 | osadzona czcionka woff2 (krój testowy, wtedy Fraunces) | A i B: działa, ł, ź, § poprawne | osadzanie woff2 działa (wynik ogólny, nie wybór kroju) |
| 6 | animacja w podglądzie pliku SVG | A: działa | wbrew zdaniu w dokumentacji |
| 7a | `![](x.svg#gh-dark-mode-only)` | B: tylko ciemny, rozmiar naturalny | za GitHubem, bez `width` |
| 7b | `<img src="x.svg#gh-dark-mode-only" width>` | B: tylko ciemny, pełna szerokość | za GitHubem: zalecane |

## Źródła (czytane 10.12.2026)

1. https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax
2. https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/about-anonymized-urls
3. https://github.com/github/markup (README, kroki renderowania)
4. https://docs.github.com/en/repositories/working-with-files/using-files/working-with-non-code-files
5. https://docs.github.com/en/account-and-profile/setting-up-and-managing-your-github-profile/customizing-your-profile/managing-your-profile-readme
