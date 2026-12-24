# Čistá silueta Audi A7 na tričko (`1.20×`, `0.60 mm` + SVG/PNG)

![Náhled na bílém tričku](./assets/preview.png)

Čistá, mírně protažená (**`1.20×`**) silueta **Audi A7 C7 Sportback** (`225.0 × 87.9 mm`) bez spodní lišty a bez loga `S7`, navržená primárně pro **bílé nebo světlé tričko**. Oproti nástěnné `3.0 mm` verzi ([`audi-a7-s7-silhouette`](../audi-a7-s7-silhouette/README.md)) má:

- **věrné sportovní proporce (`1.20×` protažení)** bez zbytečné zátěže pod koly (**4 bílé kruhy Audi zůstávají nedeformované** v poměru 1:1),
- **černý podklad pod bílými kruhy** v masce Singleframe, aby na světlém tričku vynikly,
- **ultratenkou `0.60 mm` (`3` vrstvy)** konstrukci ve **2 barvách naplno (`Z = 0.00 – 0.60 mm`)** – jen **`~4.1 g` PLA**, lehká a ohebná,
- **hotové grafické exporty (`.svg` + `300 DPI` transparentní `.png`)** pro nažehlovací papír, plotr (HTV fólii) nebo DTF potisk.

> **Soukromí:** Originální fotka auta s reálnou SPZ není v repozitáři uložena – verzuje se pouze anonymizovaná šablona [`./src/audi-a7-stencil.png`](./src/audi-a7-stencil.png).

---

## ⚠️ Praktická poznámka: Nažehlení 3D tisku vs. fólie/DTF

| Způsob | Co použít z `exports/` | Výsledek & praní |
| :--- | :--- | :--- |
| **Přímé nažehlení 3D tisku z PLA** | `audi-a7-s7-tshirt.step` (černá + bílá PLA) | **Funguje jako dekorace / sraz / focení**, ale **PLA měkne kolem `55–60 °C` a v běžné pračce/sušičce se zkroutí nebo odlepí.** Per jen šetrně ručně ve studené vodě. Nažehluj přes **pečicí papír** (krátce po sekcích, lépe s oboustrannou nažehlovací pavučinkou / vlizelínem mezi tričkem a zadní stranou). |
| **Odolný pružný 3D tisk na tričko** | `audi-a7-s7-tshirt.step` (s **TPU**) | Mnohem ohebnější a lépe snáší nošení i praní na `30 °C`. |
| **Nejlepší a plně pratelná varianta (DTF / nažehlovací papír / plotr)** | [`audi-a7-s7-tshirt.svg`](./exports/audi-a7-s7-tshirt.svg) nebo [`audi-a7-s7-tshirt-300dpi.png`](./exports/audi-a7-s7-tshirt-300dpi.png) | **Doporučeno pro běžné nošení a praní na `40 °C`.** Soubor `.svg` i `300 DPI` průhledné `.png` (`225 × 87.9 mm`) lze rovnou použít pro DTF potisk (nezrcadlit) nebo domácí nažehlovací papír na světlý textil (zapnout zrcadlové otočení). |

---

## Technická karta pro 3D tisk na Bambu Lab X2D

| Parametr | Hodnota |
| :--- | :--- |
| **Kategorie** | `art-and-gifts` |
| **Stav** | `📦 Ready to Print` |
| **CAD** | Build123d (`0.12.0`, OpenCASCADE) + Shapely + SciPy |
| **Tiskárna & režim** | Bambu Lab X2D — **Single-nozzle i Dual-nozzle** (`225 mm` se vejde i do `235.5 mm` dual limitu) + **AMS 2 Pro** |
| **Barvy** | **2 barvy PLA naplno v `Z = 0.00 – 0.60 mm`:** Černá (`body_black`), Bílá (`accent_white` — 4 kruhy) |
| **Rozměry (Š × V × Tl.)** | **`225.0 × 87.93 × 0.60 mm`** (`1.20×` protažené proporce auta) |
| **Objem / hmotnost** | `3.30 cm³` (~**`4.1 g`** PLA + malá Prime Tower) |
| **Tryska / Výška vrstvy** | `0.4 mm` / `0.20 mm` (**přesně `3` vrstvy**) |
| **Podložka** | Textured PEI (nebo Smooth PEI pro ještě hladší povrch) |
| **Podpory / Prime Tower** | **Podpory: VYPNUTO (`0`)** · **Prime Tower: ZAPNUTO (`On`)** |

---

## Soubory

- **Zdrojový generátor:** [`./src/audi-a7-s7-tshirt.py`](./src/audi-a7-s7-tshirt.py)
- **Anonymizovaná šablona:** [`./src/audi-a7-stencil.png`](./src/audi-a7-stencil.png)
- **Pro Bambu Studio (2-barevný STEP, `0.60 mm`):** [`./exports/audi-a7-s7-tshirt.step`](./exports/audi-a7-s7-tshirt.step)
- **3D náhled na GitHubu:** [`./exports/audi-a7-s7-tshirt.stl`](./exports/audi-a7-s7-tshirt.stl)
- **Záloha po barvách:** [`black.stl`](./exports/audi-a7-s7-tshirt-black.stl) · [`white.stl`](./exports/audi-a7-s7-tshirt-white.stl)
- **Vektor pro plotr / DTF / tiskárnu:** [`./exports/audi-a7-s7-tshirt.svg`](./exports/audi-a7-s7-tshirt.svg) (`35 KB`, rozměry v `mm`, průhledné pozadí)
- **Rastr pro nažehlovací papír / DTF (`300 DPI`):** [`./exports/audi-a7-s7-tshirt-300dpi.png`](./exports/audi-a7-s7-tshirt-300dpi.png) (`2657 × 1038 px` RGBA)
- **Čistý obrázek modelu na bílém pozadí (`300 DPI` JPG):** [`./exports/audi-a7-s7-tshirt.jpg`](./exports/audi-a7-s7-tshirt.jpg) (`2777 × 1158 px`, bez os a popisků)
- **Náhled na bílém podkladu:** [`./assets/preview.png`](./assets/preview.png)

---

## Jak vytisknout v Bambu Studiu (2 barvy, `3` vrstvy)

1. Přetáhni **[`audi-a7-s7-tshirt.step`](./exports/audi-a7-s7-tshirt.step)** na podložku v Bambu Studiu → *"Load these files as a single object with multiple parts?"* → **Yes**.
2. V levém panelu u `Process` přepni z **`Global`** na **`Objects`** a přiřaď 2 barvy z **AMS 2 Pro**: **černé PLA** (karoserie a výplň kolem kruhů) a **bílé PLA** (4 kruhy v masce).
3. Nastav `0.20mm Standard @BBL X2D`, **`Support`: vypnuto**, **`Prime tower`: zapnuto** a po uložení projektu jej dej do `exports/audi-a7-s7-tshirt.3mf`.
4. **Tip při sundávání z podložky:** Nech podložku **úplně vychladnout**, než tenký `0.60 mm` výtisk opatrně odloupneš špachtlí!

---

## Ověření geometrie

- **OpenCASCADE (`gemcad_check_step`):** **`6/6` validních uzavřených těles** (`open_shell_count: 0`, `invalid_solid_count: 0`), rozměry **`225.00 × 87.93 × 0.60 mm`**, objem **`3 301.97 mm³`**.
- **Přesah barev (Shapely):** `black ∩ white = 0.000000 mm²`.
- **STLs:** všechny 3 `.stl` soubory jsou `watertight = True`.
- **300 DPI PNG:** `2657 × 1038 px` `RGBA` (průhledné pozadí).

---

## Historie testů

| Datum | Materiál / metoda | Výsledek | Poznámka |
| :--- | :--- | :--- | :--- |
| — | — | *Zatím netištěno / nenažehleno* | — |
