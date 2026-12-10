# PetroFlowEU

Dashboard rynku produktów naftowych w Europie (po polsku): konsumpcja wg kraju, bilans w formie wykresu wodospadowego
(produkcja, import, transfery, zmiana zapasów, eksport, konsumpcja) oraz mapa przepływów handlowych (skąd kraj importuje i dokąd eksportuje).

**Produkty:** benzyna, olej napędowy (ON), paliwo lotnicze i nafta, LPG. **Lata:** 2019–2025 (domyślnie 2025). **Jednostki:** Mt lub kb/d.

## Źródło danych
IEA Monthly Oil Data Service (MODS): bilans produktów (MOSPRODBAL), import i eksport wg partnera (MOSIMPORTS/MOSEXPORTS)
oraz popyt wg produktu (GLOBALDEM). Dla 27 krajów OECD w Europie dostępny jest pełny bilans, dla pozostałych krajów tylko szacunek popytu.

> **Licencja danych.** Dane IEA MODS są dostępne w ramach subskrypcji. `data/petroflow-data.json` to dane pochodne z tych plików.
> Przed upublicznieniem repozytorium sprawdź, czy warunki licencji IEA na to pozwalają. Do tego czasu zalecane jest repozytorium **prywatne**.
> Mapa: Natural Earth (domena publiczna).

## Struktura
| Ścieżka | Zawartość |
|---|---|
| `app/Main.dc.html` | aplikacja (format Design/`.dc.html`, uruchamiana w Claude Artifacts) |
| `app/canvas.json` | konfiguracja planszy |
| `data/petroflow-data.json` | dane zagregowane do lat (bilans, handel, popyt) |
| `assets/europe-geo.json` | geometria mapy Europy (rzut LAEA, uproszczona) |
| `assets/refinery-banner.svg` | grafika nagłówka (generowana skryptem) |
| `scripts/data/` | budowa i weryfikacja danych, `shrink_mods.py` (odchudzanie dużych plików MODS) |
| `scripts/geo/` | generowanie mapy i grafiki rafinerii |
| `tests/` | testy logiki aplikacji i zgodności z plikami źródłowymi |

## Jak działa aplikacja
`Main.dc.html` pobiera trzy zasoby przez adresy `/_blob/<id>` (dane, mapa, grafika). To mechanizm Claude Artifacts, więc poza nim
aplikacja sama się nie uruchomi. Po przeniesieniu w inne miejsce podmień w `Main.dc.html` adresy na ścieżki do plików z `data/` i `assets/`:

| W kodzie | Plik w repozytorium |
|---|---|
| `/_blob/ed5725cc25c96abaf174776a8869c27a` | `data/petroflow-data.json` |
| `/_blob/40a2a410ff60e2354be81a7b2eeb5ac9` | `assets/europe-geo.json` |
| `/_blob/0c5d868e1dfc4cc9c4ee5ab0b7a04fd7` | `assets/refinery-banner.svg` |

## Przeliczniki
Baryłek na tonę: benzyna 8,45; ON 7,46; paliwo lotnicze 7,9; LPG 11,6. kb/d = kt × bbl/t ÷ 365; Mt = kt ÷ 1000.

## Testy
```bash
python tests/make_lib.py     # generuje tests/lib_comp.js z app/Main.dc.html
node tests/t_btn.js          # wywołuje wszystkie przyciski w każdym widoku
node tests/t_more.js         # jednostki, sumy wykresów, sortowanie, kraje spoza OECD
```
Skrypty w `scripts/` i `tests/` zawierają ścieżki robocze z miejsca, w którym powstały. Przed uruchomieniem dostosuj je do swoich katalogów.

## Znane ograniczenia danych
- Popyt spoza OECD (GLOBALDEM) może różnić się od dostaw krajowych (kilka procent; dla LPG więcej, bo obejmuje też etan).
- Niepełne szeregi: m.in. Estonia (paliwo lotnicze 2025, 5 miesięcy), Luksemburg (LPG 2019–2024 bez dostaw, użyty popyt).
- Suma partnerów z pliku handlowego bywa różna od sumy z bilansu; wtedy udziały liczone są względem większej z nich.

## Strona WWW (GitHub Pages)

Plik `index.html` w głównym katalogu to samodzielna wersja działająca w zwykłej przeglądarce (bez Claude).
Po włączeniu GitHub Pages (Settings → Pages → Deploy from branch → `main` / `/ (root)`) raport jest dostępny pod:

https://aigormeny.github.io/PetroFlowEU/

Przebudowa po zmianach w `app/Main.dc.html`:

```
python3 scripts/web/build_standalone.py
```

### Hasło

Strona jest chroniona hasłem: dane (`data/petroflow-data.enc`, `assets/europe-geo.enc`) są zaszyfrowane (AES-256-GCM, klucz z PBKDF2) i odszyfrowywane w przeglądarce po podaniu hasła. Przebudowa wymaga pliku źródłowego `data/petroflow-data.json` (lokalnie, nie jest w repozytorium) i hasła:

```
PFE_PASSWORD=twoje_haslo python3 scripts/web/build_standalone.py
```

## Aktualizacje (codziennie)

Workflow `.github/workflows/daily.yml` (GitHub Actions, codziennie ok. 6:15) uruchamia:
- `scripts/update/update_news.py` - nagłówki o ropie, paliwach i OPEC (Reuters, AP, Bloomberg, PAP) do `news.json`,
- `scripts/update/check_iea.py` - sprawdza stronę IEA MODS i zapisuje `status.json`; przy nowym wydaniu w raporcie świeci dzwoneczek z czerwoną kropką.

Po wgraniu nowych danych zatwierdź punkt odniesienia: `python3 scripts/update/check_iea.py --accept`.
Pobranie plików IEA wymaga logowania na koncie IEA, więc odbywa się ręcznie.
