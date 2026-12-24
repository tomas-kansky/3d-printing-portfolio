# Silueta Audi A7 / S7 na tričko (protažená `1.30×`, `0.60 mm` + SVG/PNG)

![Náhled na bílém tričku](./assets/preview.png)

Protažená, nižší a sportovnější varianta siluety **Audi A7 C7 / S7 Sportback** (`240.0 × 107.8 mm`) navržená primárně pro **bílé nebo světlé tričko**. Oproti pevné `3.0 mm` nástěnné verzi ([`audi-a7-s7-silhouette`](../audi-a7-s7-silhouette/README.md)) má:

- **`1.30×` protaženou siluetu auta** pro agresivnější, věrnější proporce Sportbacku (přičemž **4 kruhy Audi i logo `S7` zůstávají nedeformované** v čistém poměru 1:1),
- **černé pozadí pod bílými kruhy i pod `S7`**, aby bílé detaily na bílém/světlém tričku nezanikly,
- **ultratenkou `0.60 mm` (`3` vrstvy)** konstrukci se všemi **3 barvami naplno (`Z = 0.00 – 0.60 mm`)**, takže je lehká (~`5 g`), ohebná a bez schodů,
- **hotové grafické exporty (`.svg` + `300 DPI` transparentní `.png`)** pro nažehlovací papír, plotr (HTV fólii) nebo DTF potisk.

> **Soukromí:** Originální fotka auta s reálnou SPZ není v repozitáři uložena – verzuje se pouze anonymizovaná šablona [`./src/audi-a7-stencil.png`](./src/audi-a7-stencil.png).

---

## ⚠️ Praktická poznámka: Nažehlení 3D tisku vs. fólie/DTF

| Způsob | Co použít z `exports/` | Výsledek & praní |
| :--- | :--- | :--- |
| **Přímé nažehlení 3D tisku z PLA** | `audi-a7-s7-tshirt.step` (černá / červená / bílá PLA) | **Funguje jako dekorace / sraz / focení**, ale **PLA měkne už kolem `55–60 °C` a v běžné pračce/sušičce se zkroutí nebo odlepí.** Per pouze šetrně ručně ve studené vodě. Nažehluj přes **pečicí papír** (`~110–130 °C` jen pár sekund po sekcích s lehkým tlakem; lepší než samotné tavení je vložit mezi zadní stranu a tričko oboustrannou nažehlovací pavučinku / vlizelín). |
| **Odolný pružný 3D tisk na tričko** | `audi-a7-s7-tshirt.step` (pokud v budoucnu dokoupíš **TPU**) | Výrazně ohebnější a mnohem lépe snáší nošení i praní na `30 °C`. |
| **Nejlepší a plně pratelná varianta (DTF / nažehlovací papír / plotr)** | [`audi-a7-s7-tshirt.svg`](./exports/audi-a7-s7-tshirt.svg) nebo [`audi-a7-s7-tshirt-300dpi.png`](./exports/audi-a7-s7-tshirt-300dpi.png) | **Doporučeno pro běžné nošení a praní na `40 °C`.** Soubor `.svg` i `300 DPI` průhledné `.png` (`240 × 107.8 mm`) můžeš rovnou poslat do tiskárny/copycentra na DTF potisk (na světlé tričko se **nezrcadlí**; pokud tiskneš doma na klasický nažehlovací papír pro světlý textil, v nastavení tiskárny zapni **zrcadlové otočení**). |

---

## Technická karta pro 3D tisk na Bambu Lab X2D

| Parametr | Hodnota |
| :--- | :--- |
| **Kategorie** | `art-and-gifts` |
| **Stav** | `📦 Ready to Print` |
| **CAD** | Build123d (`0.12.0`, OpenCASCADE) + Shapely + SciPy |
| **Tiskárna & režim** | Bambu Lab X2D — **Single-nozzle (`256 × 256 mm`)** + **AMS 2 Pro** (`240 mm` šířka vyžaduje single-nozzle mód; v ose Y zbývá ~`148 mm` pro Prime Tower) |
| **Multi-color** | **3 barvy PLA naplno v `Z = 0.00 – 0.60 mm`:** Černá (`body_black`), Červená (`accent_red`), Bílá (`accent_white`) |
| **Rozměry (Š × V × Tl.)** | **`240.0 × 107.75 × 0.60 mm`** (`1.30×` protažené proporce auta) |
| **Objem / hmotnost** | `4.08 cm³` (~**`5.1 g`** PLA + malá Prime Tower) |
| **Tryska / Výška vrstvy** | `0.4 mm` / `0.20 mm` (**přesně `3` vrstvy**) |
| **Podložka** | Textured PEI (nebo Smooth PEI pro ještě hladší povrch) |
| **Podpory / Prime Tower** | **Podpory: VYPNUTO (`0`)** · **Prime Tower: ZAPNUTO (`On`)** |

---

## Soubory

- **Zdrojový generátor:** [`./src/audi-a7-s7-tshirt.py`](./src/audi-a7-s7-tshirt.py)
- **Anonymizovaná šablona:** [`./src/audi-a7-stencil.png`](./src/audi-a7-stencil.png)
- **Pro Bambu Studio (3-barevný STEP, `0.60 mm`):** [`./exports/audi-a7-s7-tshirt.step`](./exports/audi-a7-s7-tshirt.step)
- **3D náhled na GitHubu:** [`./exports/audi-a7-s7-tshirt.stl`](./exports/audi-a7-s7-tshirt.stl)
- **Záloha po barvách:** [`black.stl`](./exports/audi-a7-s7-tshirt-black.stl) · [`red.stl`](./exports/audi-a7-s7-tshirt-red.stl) · [`white.stl`](./exports/audi-a7-s7-tshirt-white.stl)
- **Vektor pro plotr / DTF / tiskárnu:** [`./exports/audi-a7-s7-tshirt.svg`](./exports/audi-a7-s7-tshirt.svg) (`50 KB`, rozměry v `mm`, průhledné pozadí)
- **Rastr pro nažehlovací papír / DTF (`300 DPI`):** [`./exports/audi-a7-s7-tshirt-300dpi.png`](./exports/audi-a7-s7-tshirt-300dpi.png) (`2834 × 1272 px` RGBA)
- **Náhled na bílém podkladu:** [`./assets/preview.png`](./assets/preview.png)

---

## Jak vytisknout v Bambu Studiu (3 barvy, `3` vrstvy)

1. Přetáhni **[`audi-a7-s7-tshirt.step`](./exports/audi-a7-s7-tshirt.step)** na podložku v Bambu Studiu → *"Load these files as a single object with multiple parts?"* → **Yes**.
2. V levém panelu u `Process` přepni z **`Global`** na **`Objects`** a přiřaď 3 barvy z **AMS 2 Pro**: černé PLA, červené PLA, bílé PLA.
3. Posuň model v ose Y trochu k okraji (např. dopředu), aby se na podložku `256 × 256 mm` pohodlně vešla i **Prime Tower**.
4. Nastav `0.20mm Standard @BBL X2D`, **`Support`: vypnuto**, **`Prime tower`: zapnuto** a po uložení projektu jej dej do `exports/audi-a7-s7-tshirt.3mf`.
5. **Tip při sundávání z podložky:** Nech podložku **úplně vychladnout**, než tenký `0.60 mm` výtisk opatrně odloupneš špachtlí – za tepla by se tenké čáry mohly vytahat!

---

## Ověření geometrie

- **OpenCASCADE (`gemcad_check_step`):** **`9/9` validních uzavřených těles** (`open_shell_count: 0`, `invalid_solid_count: 0`), rozměry **`240.00 × 107.75 × 0.60 mm`**, celkový objem **`4 083.85 mm³`**.
- **Přesah barev (Shapely):** `black ∩ red = 0.000000 mm²`, `black ∩ white = 0.000000 mm²`, `red ∩ white = 0.000000 mm²`.
- **STLs:** všechny 4 `.stl` soubory jsou `watertight = True`.
- **300 DPI PNG:** `2834 × 1272 px` `RGBA` (průhledné pozadí).

---

## Historie testů

| Datum | Materiál / metoda | Výsledek | Poznámka |
| :--- | :--- | :--- | :--- |
| — | — | *Zatím netištěno / nenažehleno* | — |
