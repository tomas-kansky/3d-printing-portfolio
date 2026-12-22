# Profil tiskárny: Bambu Lab X2D + AMS 2 Pro

Tento dokument uchovává přesné technické parametry tiskárny **Bambu Lab X2D**, aktuální hardwarovou konfiguraci a osvědčené tiskové postupy. Slouží jako zdroj pravdy při navrhování všech modelů v repozitáři.

---

## 1. Hardwarová specifikace

| Parametr | Hodnota | Poznámka pro návrh |
| :--- | :--- | :--- |
| **Konstrukce** | CoreXY, uzavřená komora | Vysoká přesnost a stabilní geometrie |
| **Dual-nozzle architektura** | Dělená konstrukce se 2 tryskami | Rychlé mechanické přepínání bez těžkých motorů na vozíku |
| **Hlavní (levá) tryska** | Direct-drive (PMSM motor s měřením průtoku a momentu) | Primární materiál, přesná extruze, do budoucna ideální pro TPU |
| **Pomocná (pravá) tryska** | Bowden (motor na zadním panelu) | Druhá barva nebo oddělovací podpůrný materiál |
| **Tiskový prostor – hlavní tryska** | **`256 × 256 × 260 mm`** | Maximální objem pro single-nozzle tisk |
| **Tiskový prostor – dual-nozzle / pravá** | **`235.5 × 256 × 256 mm`** | Při použití Prime Tower drž půdorys modelu cca **`≤ 220 × 240 mm`** |
| **Průměr a materiál trysek** | `0.4 mm` tvrzená ocel (oba hotendy) | Podporuje i `0.2 / 0.6 / 0.8 mm` (připraveno pro abrazivní CF/GF filamenty) |
| **Max. teplota hotendů** | `300 °C` | — |
| **Max. teplota podložky** | `120 °C` | Aktuálně **Textured PEI Plate** (texturovaný spodní povrch) |
| **Aktivní vyhřívání komory** | Až **`65 °C`** | Automatické přepínání *Cooling Mode* (PLA) a *Heat Mode* (ABS/ASA/PC/PA) |
| **Filtrace vzduchu** | 3-stupňová (G3 + H12 HEPA + aktivní kokosové uhlí) | Bezpečnější provoz v místnosti i při budoucím tisku technických plastů |
| **AMS jednotka** | **AMS 2 Pro** | Automatické podávání, správa více barev a materiálů |
| **Aktuální materiály** | **PLA**, **PETG** | Výchozí kombinace pro prototypování, funkční díly i oddělovací podpory |

> **Poznámka k rychlosti a chlazení:** Tiskárna zvládá rychlosti až `1000 mm/s` a zrychlení `20 000 mm/s²` (standardní průtok `40 mm³/s`). Pro **PLA** musí běžet komora v režimu chlazení (*Cooling Mode*), aby nedocházelo k měknutí filamentu nad heatbreakem (*heat creep*).

---

## 2. Výchozí role trysek (doporučení)

- **Levá (hlavní, direct-drive):** Primární konstrukční filament modelu (největší objem tisku, přesné retrakce, v budoucnu pružné materiály typu TPU).
- **Pravá (pomocná, Bowden):**
  1. Oddělovací podpůrná vrstva (např. PETG pro PLA model nebo PLA pro PETG model).
  2. Druhá dominantní barva při dvoubarevném tisku (výrazná úspora přepínání v AMS a minimální odpad).

---

## 3. Dual-Nozzle trik: PLA ↔ PETG oddělovací podpory (`Z = 0 mm`)

PLA a PETG se spolu chemicky **nepojí**. Díky dvěma odděleným tryskám na X2D **nedochází ke křížové kontaminaci taveniny** uvnitř jedné trysky (což u single-nozzle tiskáren často způsobuje oslabení dílu mezi vrstvami).

| Nastavení v Bambu Studio | Doporučená hodnota | Důvod |
| :--- | :--- | :--- |
| **Support/raft base** | Stejný materiál jako model (`Default`) | Nižší spotřeba přepínání trysek a spolehlivá adheze podpory k podložce |
| **Support/raft interface** | Druhý materiál (PETG pro PLA model / PLA pro PETG model) | Využití druhé trysky pouze v kontaktní vrstvě |
| **Top Z distance** | **`0 mm`** | Dokonale hladký a rozměrově přesný spodek převisu |
| **Bottom Z distance** | **`0 mm`** | Snadné odloupnutí podpory i z horních ploch modelu |
| **Top interface layers** | `2–3` vrstvy | Dostatečně pevná oddělovací plocha bez protržení |
| **Top interface spacing** | `0 mm` (plná vrstva) | Hladký obtisk pod převisem |
| **Prime Tower** | Zapnuto | Stabilní tlak v obou tryskách před přechodem na rozhraní |

> **Pozor:** Při tisku **PETG** s podporou z **PLA** hlídej teplotu podložky a komory (komora v chladnějším režimu), aby PLA v podpůrné vrstvě příliš neměklo a drželo svůj tvar.

---

## 4. Kalibrované hodnoty z praxe (průběžně doplňovat)

Sem zapisuj reálně změřené hodnoty z testovacích výtisků ve složce [`models/calibration/`](../models/calibration/README.md). Při změně hodnot aktualizuj také `shared/openscad/x2d_constants.scad`.

| Parametr | Výchozí hodnota | Ověřeno (datum / filament) | Poznámka |
| :--- | :--- | :--- | :--- |
| `CLEARANCE_PRESS` (lisovaný spoj, na stranu) | `0.08 mm` | *Zatím nekalibrováno* | — |
| `CLEARANCE_SNUG` (těsný zasouvací spoj, na stranu) | `0.15 mm` | *Zatím nekalibrováno* | — |
| `CLEARANCE_SLIDE` (posuvný spoj, na stranu) | `0.22 mm` | *Zatím nekalibrováno* | — |
| `CLEARANCE_PIP` (print-in-place kloub, mezera) | `0.32 mm` | *Zatím nekalibrováno* | — |
| Textura Textured PEI (vliv na první vrstvu) | `0.4–0.8 mm` zkosení | Výchozí DFAM doporučení | Zabraňuje efektu sloní nohy |
