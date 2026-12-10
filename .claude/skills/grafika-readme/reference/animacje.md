# Przepisy animacji w stylu profilu

Własne przepisy dla generatora `narzedzia/profil.py` (kolory: paleta z `SKILL.md`, § 1). Inspiracja ogólnym podejściem:
https://github.com/dvy1987/svg-creation (MIT); kod poniżej napisany od zera.

Zasady wspólne: [propozycja] tej sesji, z celu „spokojnie, formalnie” (styl: `profil.py`); ważne po
akceptacji właściciela i do zestawienia z jego wzorcami (`SKILL.md`, § 2).
- Ruch rzadki i wolny: cykl 4-10 s, zmiana trwa ułamek cyklu, reszta to spokój.
- Jeden ruchomy element na panel (wyjątek: rozproszone okna, jeśli każde ledwo widoczne).
- Animuj `opacity` i `transform` (tanie dla przeglądarki). `transform-origin` podawaj w pikselach viewBox
  i dodaj `transform-box: fill-box`, jeśli ma być środek elementu.
- Klatka spoczynkowa (początek animacji) jest pełnym obrazem: tak obraz wygląda przed startem animacji
  i tam, gdzie animacja nie działa.
- Każdy blok CSS kończ wyłącznikiem:
  ```css
  @media (prefers-reduced-motion: reduce) { .ruch { animation: none } }
  ```
- Na GitHubie ten wyłącznik nie zadziałał (test 11.12, Safari, „Redukuj ruch”): zostaje w kodzie, ale ruch
  musi być spokojny sam z siebie (wolny, mały, bez błysków, najlepiej jednorazowy przy wczytaniu).
- CSS i SMIL (`<animate>`) działają na GitHubie (test 11.12). SMIL w ogóle nie widzi wyłącznika, więc
  domyślnie CSS; SMIL tam, gdzie CSS nie sięga (np. atrybuty `height`, `y`). Szczegóły: `github.md`.
- Nazwy klas krótkie i po polsku (`.rosnie`, `.puls`), jak w generatorze.

## 1. Jednorazowe wyrastanie słupków (miasto, wykresy)

Wzorzec #9 (5/5): słupki raz wyrastają przy wczytaniu i stoją. Animacja bez pętli, więc spokojna.

```css
.rosnie { transform-box: fill-box; transform-origin: bottom; animation: rosnie 1.2s ease-out both }
@keyframes rosnie { from { transform: scaleY(0) } to { transform: scaleY(1) } }
```
Opóźnienie per słupek (`style="animation-delay:.02s"` rosnące z numerem tygodnia) daje falę od lewej.
Przy reduced-motion `animation: none`: słupki stoją od razu. Uwaga: `both` w `animation` ukrywa słupek
do startu; bez animacji jest widoczny, więc klatka spoczynkowa jest pełna.

Odrzucone: migotanie neonu (wzorzec #21, „absolutnie nieformalne”); neony zostają w makiecie 3D.

## 2. Puls punktu (np. „ten tydzień”, adres strony)

```css
.puls { transform-box: fill-box; transform-origin: center; animation: puls 3s ease-in-out infinite }
@keyframes puls { 0%, 100% { transform: scale(1); opacity: .9 } 50% { transform: scale(1.5); opacity: .4 } }
```
Kolor akcentu motywu (`#3f6fd8` jasny, `#5b8def` ciemny). Dla aureoli: drugi, większy okrąg pod punktem pulsuje, sam punkt stoi.

## 3. Wjazd linii (podkreślenie, oś wykresu)

Linia rysuje się od lewej raz na cykl, potem stoi. Długość `L` = długość linii (dla `<line>` po prostu
różnica x).

```css
.wjazd { stroke-dasharray: L; animation: wjazd 8s ease-out infinite }
@keyframes wjazd { 0% { stroke-dashoffset: L } 15%, 100% { stroke-dashoffset: 0 } }
```
Bez animacji `stroke-dashoffset` wynosi 0, czyli linia jest cała: dobra klatka spoczynkowa.
W Pythonie: `f".wjazd{{stroke-dasharray:{L};...}}"` (podwójne klamry w f-stringu).

## 4. Okna zapalające się wieczorem (miasto)

Kilka losowych okien (`r.random()` z ustalonym ziarnem, jak w `miasto()`) dostaje klasę `.okno` i własne
opóźnienie, żeby nie mrugały razem.

```css
.okno { animation: okno 9s ease-in-out infinite }
@keyframes okno { 0%, 70%, 100% { opacity: .9 } 80%, 90% { opacity: .25 } }
```
Opóźnienie per okno atrybutem w pliku SVG (README usuwa `style=`, SVG nie): `style="animation-delay:-3.2s"`
(ujemne, żeby nie startowały razem). Najwyżej kilkanaście okien, reszta stoi.

## 5. Powolny przejazd kadru (nagłówek)

Obraz w `clipPath` przesuwa się o kilkanaście pikseli tam i z powrotem (efekt Kena Burnsa, bez zoomu).

```css
.jazda { animation: jazda 20s ease-in-out infinite alternate }
@keyframes jazda { from { transform: translateX(0) } to { transform: translateX(-16px) } }
```
Obraz musi być szerszy od okna o tę drogę. Dla pętli ze sceny 3D: sekwencja klatek w jednym SVG to
szybko kilka MB; rozważ GIF/WebP (stan w `github.md`) albo kilka klatek przenikanych `opacity`.

## 6. Przenikanie nagłówka (szeryf)

Wzorzec #5 (4/5): kilka wersji napisu lub kadru nakłada się i przenika płynnie, jasny tekst na granacie.
Właściciel woli pogrubione wersaliki. N warstw, każda widoczna przez 1/N cyklu:

```css
.klatka { opacity: 0; animation: klatka 12s infinite }   /* 3 klatki po 4 s */
.klatka:nth-of-type(2) { animation-delay: 4s }
.klatka:nth-of-type(3) { animation-delay: 8s }
@keyframes klatka { 0%, 33% { opacity: 1 } 40%, 93% { opacity: 0 } 100% { opacity: 1 } }
@media (prefers-reduced-motion: reduce) { .klatka { animation: none } .klatka:first-of-type { opacity: 1 } }
```

## Szkielet w generatorze

```python
ANIM = ".rosnie{...}@keyframes rosnie{...}" \
       "@media (prefers-reduced-motion:reduce){.rosnie{animation:none}}"
# w svg(): style = font_face(...) + ... + ANIM, a elementowi klasa "rosnie"
```
Uwaga: `tekst()` już ustawia `class=`; dla tekstu dodaj klasę do argumentu `klasa` („f klatka”).
