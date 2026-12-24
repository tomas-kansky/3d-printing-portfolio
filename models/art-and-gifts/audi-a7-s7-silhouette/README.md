# Silueta Audi A7 / S7 na zeď (3 barvy PLA)

![Náhled siluety Audi A7 / S7](./assets/preview.png)

Nástěnná 3D silueta **Audi A7 C7 Sportback (přestavba na S7)** vytvořená přímo podle fotky auta v předním 3/4 pohledu – **bez SPZ** (čistá maska Singleframe se žebrováním a bílými 4 kruhy), propojená v **jeden pevný kus** s integrovaným tříbarevným logem **`S7`** pod předními koly.

> **Soukromí:** Originální fotka auta s reálnou SPZ není v repozitáři uložena – verzuje se pouze čistá anonymizovaná šablona [`./src/audi-a7-stencil.png`](./src/audi-a7-stencil.png).

---

## Technická karta a doporučené nastavení pro Bambu Lab X2D

| Parametr | Hodnota |
| :--- | :--- |
| **Kategorie** | `art-and-gifts` |
| **Stav** | `📦 Ready to Print` |
| **CAD** | Build123d (`0.12.0`, OpenCASCADE) + Shapely + SciPy |
| **Tiskárna** | Bambu Lab X2D (Textured PEI) |
| **Multi-color** | **AMS 2 Pro (3 barvy PLA):** Černá (`body_black`), Červená (`accent_red`), Bílá (`accent_white`) |
| **Rozměry (Š × V × Tl.)** | **`200.0 × 113.2 × 3.0 mm`** |
| **Objem / hmotnost** | `18.24 cm³` (~`23 g` PLA + malá Prime Tower) |
| **Struktura vrstev (`0.20 mm`)** | Vrstvy `1–11` (`0.0 – 2.2 mm`): **100 % jednobarevné černé PLA** · Vrstvy `12–15` (`2.2 – 3.0 mm`, `0.8 mm`): **3-barevná horní vrstva** (jen **4 vrstvy** s výměnou filamentu!) |
| **Tryska / Výška vrstvy** | `0.4 mm` / `0.20 mm` (`0.20mm Standard @BBL X2D`) |
| **Perimetry / Výplň** | `3` stěny / `15 %` (spodní `4` + horní `5` vrstev vytisknou většinu siluety plně) |
| **Podpory** | **VYPNUTO (`0`)** – tiskne se rovnou plochou zadní stranou na podložce |
| **Prime Tower** | **Zapnuto (`On`)** – čisté přechody mezi černou, červenou a bílou |

---

## Soubory

- **Zdrojový generátor:** [`./src/audi-a7-s7-silhouette.py`](./src/audi-a7-s7-silhouette.py)
- **Anonymizovaná šablona:** [`./src/audi-a7-stencil.png`](./src/audi-a7-stencil.png)
- **Pro Bambu Studio (3-barevný STEP – preferováno):** [`./exports/audi-a7-s7-silhouette.step`](./exports/audi-a7-s7-silhouette.step)
- **3D náhled na GitHubu:** [`./exports/audi-a7-s7-silhouette.stl`](./exports/audi-a7-s7-silhouette.stl)
- **Záloha po jednotlivých barvách:** [`black.stl`](./exports/audi-a7-s7-silhouette-black.stl) · [`red.stl`](./exports/audi-a7-s7-silhouette-red.stl) · [`white.stl`](./exports/audi-a7-s7-silhouette-white.stl)
- **Náhled:** [`./assets/preview.png`](./assets/preview.png)

---

## Jak vytisknout ve 3 barvách v Bambu Studiu

1. Přetáhni **[`audi-a7-s7-silhouette.step`](./exports/audi-a7-s7-silhouette.step)** na podložku v Bambu Studiu.
   - Pokud se zobrazí dotaz *"Load these files as a single object with multiple parts?"* → klikni **Yes**.
2. V levém panelu u **Process** přepni z **`Global`** na **`Objects`**.
   - Uvidíš 3 skupiny těles (v `.step` jsou již barevně odlišené podle RGB):
     - **Černá tělesa** (`Z = 0..2.2` základna + `Z = 2.2..3.0` horní obrys) → přiřaď **černé PLA**.
     - **Červený kosočtverec** (v logu `S7`) → přiřaď **červené PLA**.
     - **Bílé detaily** (4 kruhy v masce + písmena `S` a `7`) → přiřaď **bílé PLA**.
3. Ujisti se, že **`Support`** je **vypnuto**, **`Prime tower`** je **zapnuto**, `Wall loops: 3`, klikni na **`Slice plate`** → zkontroluj v náhledu (`Preview`), že přechod barev začíná až od 12. vrstvy (`2.20 mm`).
4. Po nastavení ulož projekt přes `Ctrl + S` do `exports/audi-a7-s7-silhouette.3mf`.

> **Tip na přichycení na zeď:** Zadní strana je dokonale rovná (`Z = 0`). Nejlépe drží na tenkých pěnových oboustranných polštářcích (např. 3M Command / tesa Powerstrips), které pak jdou sundat bez poškození malby.

---

## Ověření geometrie

- **OpenCASCADE (`gemcad_check_step`):** `10/10` validních uzavřených těles (`open_shell_count: 0`, `invalid_solid_count: 0`), rozměry přesně **`200.00 × 113.16 × 3.00 mm`**, celkový objem **`18 240.2 mm³`**.
- **Přesah barevných vrstev (Shapely kontrola `Z = 2.2..3.0 mm`):**
  - `black_top ∩ red = 0.000000 mm²`
  - `black_top ∩ white = 0.000000 mm²`
  - `red ∩ white = 0.000000 mm²`
- **Jednodílná propojenost:** `assert connected_components == 1` na celé černé základně (kola, maska, lišta i logo `S7` jsou spojené do jediného pevného celku).

---

## Historie tiskových testů

| Datum | Filament / profil | Výsledek | Poznámka |
| :--- | :--- | :--- | :--- |
| — | — | *Zatím netištěno* | — |
