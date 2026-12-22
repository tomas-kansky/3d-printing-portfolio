# Krycí krabička místo vypínače 86×86 mm

![Náhled tiskové podložky](./assets/preview.png)

Dvoudílná nízkoprofilová záslepka / krycí krabička `86 × 86 mm` nahrazující dotykový vypínač (např. Tuya) na standardní elektroinstalační krabici ve zdi (`KU 68`). Skryje vodiče ve Wago svorkách i montážní šroubky a nabízí čisté, bezšroubové čelo se zacvakávacím víčkem.

---

## Technická karta a doporučené nastavení pro Bambu Lab X2D

| Parametr | Hodnota |
| :--- | :--- |
| **Kategorie** | `home-and-living` |
| **Stav** | `📦 Ready to Print` |
| **CAD** | Build123d (`0.12.0`, OpenCASCADE `.step` + `.stl`) |
| **Tiskárna** | Bambu Lab X2D (Textured PEI) |
| **Režim trysek** | Single (levá hlavní tryska) |
| **Materiál** | **PETG** (doporučeno pro pružnost západek a elektroinstalaci) nebo **PLA** (pro přesný matný odstín ke zdi – západky jsou v klidu bez trvalého pnutí) |
| **Tryska / Výška vrstvy** | `0.4 mm` / `0.20 mm` |
| **Perimetry / Výplň** | `4` stěny (`Wall loops`) / `15–20 %` Gyroid |
| **Podpory** | **VYPNUTO (`0` podpor)** – všechny náběhy a západky jsou pod `45°` |
| **Vnější rozměry (Š × H × V)** | **`86.0 × 86.0 × 14.0 mm`** (`12.0 mm` vnitřní hloubka od zdi) |
| **Rozteč montážních šroubků** | **`53.0 – 66.0 mm`** (oválné drážky pro `Ø 3.5 mm` šroubky s půlkulatou hlavou do `Ø 8.5 mm`) |
| **Tisková deska (oba díly)** | `179.6 × 86.0 × 14.0 mm` (vejde se i v dual-nozzle limitu) |

---

## Soubory a jak je vytisknout

- **Zdrojový kód:** [`./src/wall-switch-cover-86.py`](./src/wall-switch-cover-86.py)
- **Doporučeno pro Bambu Studio (oba díly rovnou správně položené):**
  - [`./exports/wall-switch-cover-86-print-plate.step`](./exports/wall-switch-cover-86-print-plate.step) *(hladké B-Rep křivky – preferováno)*
  - [`./exports/wall-switch-cover-86-print-plate.stl`](./exports/wall-switch-cover-86-print-plate.stl)
- **Samostatné díly:**
  - Základna: [`wall-switch-cover-86-base.step`](./exports/wall-switch-cover-86-base.step) / [`.stl`](./exports/wall-switch-cover-86-base.stl) (`81.20 × 81.20 × 11.80 mm`)
  - Krytka: [`wall-switch-cover-86-lid.step`](./exports/wall-switch-cover-86-lid.step) / [`.stl`](./exports/wall-switch-cover-86-lid.stl) (`86.00 × 86.00 × 14.00 mm`)
- **Sestavený náhled:** [`wall-switch-cover-86.step`](./exports/wall-switch-cover-86.step) / [`.stl`](./exports/wall-switch-cover-86.stl)

> **Tip pro vzhled čela:** Krytka (`lid`) je na tiskové desce otočená čelem dolů na **Textured PEI** podložku, takže přední strana získá jednolitý matný strukturovaný povrch. Základna (`base`) i krytka (`lid`) mají na spodní hraně zkosení (`0.5 mm` a `0.8 mm × 45°`) proti efektu sloní nohy.

---

## Ověření geometrie a DFM (`gemcad_check_step`)

- **Základna (`base`):** validní watertight těleso (`19 834 mm³`), min. síla stěny `1.65 mm`, převisy nad `45°` pouze `0.01 %`, `0` ostrých hran, `0` vad.
- **Krytka (`lid`):** validní watertight těleso (`23 387 mm³`), min. síla stěny `2.00 mm`, převisy nad `45°` pouze `0.19 %`, `0` ostrých hran, `0` vad.
- **Sestava (`base` + `lid`):** **`0.0 mm³` kolize / přesahů**, `boundary_half_edges == 0`, vůle `0.20 mm`/strana v XY i v ose Z (`0.30–0.40 mm` kolem západek v klidové poloze).

---

## Montáž a bezpečnostní upozornění

> **⚠️ Bezpečnost:** Před montáží vždy **vypni příslušný jistič** a ověř zkoušečkou, že vodiče nejsou pod napětím. Nevyužité konce vodičů bezpečně izoluj/uzavři do certifikovaných svorek (např. Wago 221) uvnitř krabice `KU 68`.

1. Původními dvěma šroubky **`Ø 3.5 mm`** přišroubuj základnu (`base`) ke krabici ve zdi – oválné drážky pokryjí rozteč `53–66 mm` a dovolí srovnat základnu do vodováhy. Vodiče/svorky volně projdou středovým výřezem (`32 × 48 mm`).
2. Nacvakni čelní krytku (`lid`) tak, aby **dvě malé drážky pro plochý šroubovák směřovaly dolů k podlaze** (při sundávání se nezničí malba nahoře a drážky nejsou ze stoje vidět).

---

## Historie tiskových testů

| Datum | Filament / profil | Výsledek | Poznámka |
| :--- | :--- | :--- | :--- |
| — | — | *Zatím netištěno* | — |
