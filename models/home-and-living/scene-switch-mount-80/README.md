# Montážní krytka pod scénický vypínač 80×80 mm

![Náhled modelu](./assets/preview.png)

Jednodílná montážní destička **`80 × 80 × 3.0 mm`**, která nahrazuje původní plechový rámeček (`81 × 81 × 3 mm`) na standardní krabici ve zdi (`KU 68`). Poskytuje velkou rovnou čelní plochu pro přilepení magnetického **scénického vypínače `86 × 86 mm`** (zůstane tak úplně schovaná za ním s okrajem `3 mm` na každou stranu), zatímco **hlavičky dvou `Ø 3.5 mm` šroubků jsou zapuštěné pod úroveň přední plochy**.

---

## Technická karta a doporučené nastavení pro Bambu Lab X2D

| Parametr | Hodnota |
| :--- | :--- |
| **Kategorie** | `home-and-living` |
| **Stav** | `📦 Ready to Print` |
| **CAD** | Build123d (`0.12.0`, OpenCASCADE `.step` + `.stl`) |
| **Tiskárna** | Bambu Lab X2D (Textured PEI) |
| **Režim trysek** | Single (levá hlavní) nebo Dual-nozzle pro oddělovací rozhraní podpor |
| **Materiál** | **PETG** nebo **PLA** (doba tisku cca `12–15 min`, objem `11.3 cm³`) |
| **Tryska / Výška vrstvy** | `0.4 mm` / `0.20 mm` |
| **Perimetry / Výplň** | `4` stěny / **`100 %` výplň** (nebo `9` spodních + `8` horních plných vrstev → plný masivní díl) |
| **Podpory** | *Normal (auto) → On build plate only* (vytvoří jen 2 malé podložky pod `1.6 mm` kapsami pro hlavy šroubků; na X2D lze použít i PLA↔PETG rozhraní s `Z = 0 mm`) |
| **Vnější rozměry (Š × H × V)** | **`80.0 × 80.0 × 3.0 mm`** (`1.8 mm` deska na zdi + `1.2 mm` zadní nálitek do krabice `KU 68`) |
| **Rozteč a velikost drážek** | Rozteč **`60.0 mm`** (`56.4 mm` vnitřní / `63.6 mm` vnější hrana), 2 svislé oválné drážky **`3.6 × 14.0 mm`** (bez klíčové dírky) |
| **Zapuštění hlav šroubků** | Hloubka **`1.6 mm`** (`45°` náběh, rovné dno `7.8 × 18.2 mm`), pod hlavou **`1.4 mm`** plného plastu (`7` vrstev) |

---

## Soubory

- **Zdrojový kód:** [`./src/scene-switch-mount-80.py`](./src/scene-switch-mount-80.py)
- **Projekt Bambu Studio (s nastavením tisku pro X2D):** [`./exports/scene-switch-mount-80.3mf`](./exports/scene-switch-mount-80.3mf)
- **Pro Bambu Studio (čistý CAD):** [`./exports/scene-switch-mount-80.step`](./exports/scene-switch-mount-80.step)
- **3D náhled na GitHubu:** [`./exports/scene-switch-mount-80.stl`](./exports/scene-switch-mount-80.stl)
- **Náhled:** [`./assets/preview.png`](./assets/preview.png)

> **Jak model položit na podložku:** Po otevření `.step` v Bambu Studio už leží rovnou správně – **rovnou čelní lepicí plochou dolů na Textured PEI** (`Z = 0`). Oba zadní `1.2 mm` nálitky míří nahoru a při montáži zapadnou do otvoru krabice `KU 68` ve zdi.

---

## Ověření geometrie a DFM (`gemcad_check_step`)

- **Validita & síť:** `valid_solid_count: 1`, `open_shell_count: 0`, `boundary_half_edges: 0` (watertight & manifold).
- **Rozměry:** přesně `80.00 × 80.00 × 3.00 mm` (`11 286.8 mm³`).
- **DFM (FDM, `0.4 mm`):** **`0` vad**, min. síla stěny **`1.40 mm`** (`p10/p50/p90: 1.80 mm`, `100 %` pokrytí paprsky), převisy pouze `1.43 %` (dvě malé dosedací plošky v zapuštění šroubků), `0` ostrých hran.
- **Řezy:** `XZ` (`Y = 0`) i `YZ` (`X = +30.0 mm`) řezy potvrzují čisté nekroucené `45°` prolisy i svislé drážky.

---

## Montáž a bezpečnostní upozornění

> **⚠️ Bezpečnost:** Před montáží vždy **vypni jistič** a ověř zkoušečkou, že vodiče nejsou pod napětím. Odpojené vodiče bezpečně uzavři do certifikovaných svorek (např. Wago 221) uvnitř krabice `KU 68`.

1. Přilož destičku **zadními nálitky směrem do krabice ve zdi**.
2. Našroubuj dva původní šroubky **`Ø 3.5 mm`** do svislých drážek (`±5.2 mm` posuv umožní přesné srovnání do vodováhy). Hlavičky šroubků se zapustí pod rovinu čela.
3. Na rovnou, očištěnou a odmaštěnou čelní plochu přilep základnu / magnetickou část scénického vypínače **`86 × 86 mm`**.

---

## Historie tiskových testů

| Datum | Filament / profil | Výsledek | Poznámka |
| :--- | :--- | :--- | :--- |
| — | — | *Zatím netištěno* | — |
