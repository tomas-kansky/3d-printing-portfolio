# AI modely, zkušenosti a osvědčené postupy (`3d-printing-portfolio`)

Tento dokument shrnuje dosavadní průběh a technické poznatky z vývoje repozitáře a pomáhá vybrat správný model i nastavení v **Google Antigravity** pro tvorbu dalších 3D modelů.

---

## 1. Co jsme zatím vybudovali a ověřili v praxi

1. **Inicializace repozitáře a struktura:**
   - Založen veřejný repozitář `3d-printing-portfolio` propojený s centrálním `agentic-design-framework` metodou **Zero-Footprint** (bez Git submodulů).
   - Navrženo 7 doménových kategorií v `models/` + centrální tabulka [`models/INDEX.md`](../models/INDEX.md), duální licence (MIT pro kód + CC BY-NC-SA 4.0 pro modely a obrázky) a ochrana `.gitignore` proti commitu naslicovaného G-codu (`*.gcode`, `*.gcode.3mf`).
2. **Přechod z OpenSCAD na `Build123d` (OpenCASCADE):**
   - Původní OpenSCAD `2021.01` byl odinstalován a nahrazen moderním B-Rep jádrem **`Build123d 0.12.0` + `cadquery-ocp 7.9.3.1.1`** v izolovaném venv pluginu **CAD and Simulation**.
   - Výstupem každého modelu je **`.step`** (čisté hladké křivky pro Bambu Studio), **`.stl`** (interaktivní 3D náhled přímo na GitHubu, bez Git LFS), **`assets/preview.png`** a po nastavení tisku i projektový **`exports/<model-slug>.3mf`**.
3. **První reálný model – [`scene-switch-mount-80`](../models/home-and-living/scene-switch-mount-80/README.md):**
   - Jednodílná montážní destička **`80.0 × 80.0 × 3.0 mm`** nahrazující plechový rámeček (`81 × 81 × 3 mm`) na krabici `KU 68` pod magnetický scénický vypínač `86 × 86 mm`.
   - Z fotek s posuvným měřítkem (`63.5 mm` vnější / `56.5 mm` vnitřní rozpětí) byla odvozena přesná rozteč **`60.0 mm`** a šířka drážky **`3.60 mm`** (`3.5 mm` + `0.10 mm` FDM vůle).
   - Kvůli mírně pootočené krabici ve zdi jsou drážky svisle prodloužené (`14.0 mm`, bez klíčového rozšíření).
   - Rozpočet tloušťky: **`1.80 mm`** rovná deska na zdi + **`1.20 mm`** zadní `45°` nálitky do otvoru `KU 68` = celkem `3.00 mm`; čelní zapuštění hluboké **`1.60 mm`** skryje hlavy šroubků a pod hlavou nechá **`1.40 mm`** (`7` vrstev) plného plastu.
   - Projekt z Bambu Studia je verzovaný jako [`exports/scene-switch-mount-80.3mf`](../models/home-and-living/scene-switch-mount-80/exports/scene-switch-mount-80.3mf).

---

## 2. Zachycené technické poznatky (pro člověka i AI)

Technické `Build123d` recepty pro slabší/rychlé modely jsou zabalené přímo do automatického workspace skillu [`.agents/skills/x2d-cad-modeling/SKILL.md`](../.agents/skills/x2d-cad-modeling/SKILL.md) a jeho přílohy [`references/build123d-patterns.md`](../.agents/skills/x2d-cad-modeling/references/build123d-patterns.md). Nejdůležitější body:

### CAD a export (`Build123d 0.12.0` + Windows)
- **Prázdný 300B `.step` soubor:** `export_step` v `build123d 0.12.0` selže nebo zapíše prázdnou hlavičku pro potomky přidané do `Compound` (`shape.parent is not None`) nebo pro jednodílný `Part` obalující `TopoDS_Compound`. Řešení: rozbalit `solids[0]` a při exportu vždy volat čerstvou funkci `build_*()`.
- **Kolize souborů při paralelním spouštění:** Nikdy nespouštět `scripts/build-model.ps1` současně s MCP `cadquery_or_build123d_execute` na ten samý `.step` soubor (Windows file lock). Nejprve spustit export, až po dokončení kontrolu/řezy.
- **Vždy hlídat `__main__`:** MCP `exec()` spouští skript s `__name__ == "__main__"`, proto používat pojistku `Path(sys.argv[0]).resolve() == Path(__file__).resolve()`.
- **Osy a zkosení:** `SlotCenterToCenter` je ve výchozím nastavení vodorovný – pro svislé drážky vždy předávat `rotation=90`. Spodní `45°` zkosení na `Z = 0` dělat *hned* po vytažení základního tvaru (před řezáním kapes).

### Bambu Studio & Bambu Lab X2D + AMS 2 Pro
- **Oranžová/červená barva políčka + šipka `↺`:** Neznamená chybu – pouze ukazuje parametry, které jsi změnil oproti továrnímu profilu (`0.20mm Standard @BBL X2D`).
- **Mělké rovné kapsy (např. zapuštění hlavy šroubku `1.6 mm`):** V záložce `Support` používat **`normal(auto)` + `On build plate only`** (ne `tree(auto)`).
- **Když AMS 2 Pro napájí jen jednu trysku** (`Auxiliary Nozzle: AMS Not installed`): Nechat `Support/raft base` i `interface` na **`Default`**. Kombinaci **PLA ↔ PETG s `Z distance = 0 mm`** zapínat jen tehdy, když jsou v X2D fyzicky osazené **obě oddělené trysky** (jinak by se materiály smíchaly v jedné tavenině a oslabily výtisk).
- **Tenké desky (`~1.8–3.0 mm`):** Výchozích `4` spodních + `5` horních plných vrstev (`0.8 + 1.0 = 1.8 mm`) už desku vytiskne jako plný plast; zvýšení `Wall loops` na `4` zpevní hlavně okolí šroubových děr.
- **Synchronizace `.3mf` při úpravě geometrie:** Soubor `exports/<model-slug>.3mf` AI nikdy nemaže ani nepřepisuje. Po přegenerování `.step`/`.stl` jej v Bambu Studiu aktualizuj přes *Reload from disk* / *Replace with STL/STEP* a znovu ulož.

---

## 3. Jaký AI model a nastavení v Antigravity vybrat

**Orchestrator není povinný** – je to jen chytrý režim, který v jedné konverzaci spojí dva modely:
- **Plánovač (Planner):** vymyslí správnou geometrii z fotek a zadání, ohlídá vůle, tolerance a zkontroluje výsledek.
- **Executor:** rychlý a úsporný model (**`Gemini Helium`**), který provede psaní kódu, exporty, spuštění DFM kontrol a Git commit.

Díky novému workspace skillu [`.agents/skills/x2d-cad-modeling/`](../.agents/skills/x2d-cad-modeling/SKILL.md) dnes spolehlivě funguje i **samostatný slabší/rychlý model** na běžné úpravy a jednodušší díly.

| Typ úkolu | Doporučené nastavení | Proč |
| :--- | :--- | :--- |
| **Nový běžný model z popisu nebo fotek se šuplérou** *(doporučený výchozí režim)* | **`Orchestrator`**: Planner **`Gemini Neon` (`High`)** + Executor **`Gemini Helium` (`High`)** | Nejlepší poměr přesnosti, rychlosti a spotřeby kvóty. |
| **Jednoduchý díl nebo úprava existujícího modelu** *(změna rozměru, posun drážky, jednoduchá krabička/držák)* | Samostatný **`Gemini Helium` (`High`)** *(pro úplné drobnosti `Medium`)* | Orchestrator není potřeba; skill dá rychlému modelu přesný recept krok za krokem. |
| **Složité vícedílné sestavy, panty, pružné západky a přesné mechanismy** | **`Orchestrator`**: Planner **`Gemini Carbon` (`High`)** *(nebo samostatný **`Gemini Neon` (`Extra`)**)* | Vyšší rozvaha při návrhu prostorových vazeb a tolerancí šetří nepovedené tisky. |
| **Dotazy k Bambu Studiu, úpravy README, drobné dokumentační změny** | Samostatný **`Gemini Helium` (`Low` / `Medium`)** | Okamžitá odpověď a minimální spotřeba kvóty. |

### Praktické tipy pro nastavení a kvótu
1. **Kde přepnout plánovač v Orchestratoru:** V Antigravity App v *Settings → Models & Usage → Orchestrator Settings* (případně při najetí myší na `Orchestrator` ve výběru modelu jen pro jednu konverzaci).
2. **Nová konverzace pro každý nový model:** Veškeré know-how už je uložené v repozitáři (`AGENTS.md`, `docs/`, `.agents/skills/x2d-cad-modeling/`). Založením nového chatu pro další model dostaneš rychlejší odpovědi a nebudeš platit kvótou za dlouhou starou historii.
3. **Pokud používáš Free / AI Plus plán:** Plnohodnotně postačí **`Gemini Helium` (`High`)** – právě pro něj je workspace skill `x2d-cad-modeling` napsaný.
