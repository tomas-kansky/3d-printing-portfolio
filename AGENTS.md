# Agent Guidelines

Před zahájením práce a pročtením celého projektu načti kontext, globální pravidla a metodiku z centrálního repozitáře [Agentic Design Framework](https://github.com/tomas-kansky/agentic-design-framework) přes Git v konzoli (např. ověř lokální přítomnost v workspace `C:\Users\tomat\Documents\Programming Projects\agentic-design-framework` nebo stáhni pomocí `git clone --depth 1 https://github.com/tomas-kansky/agentic-design-framework.git`).

---

## Rozcestník znalostní báze projektu

Před návrhem, úpravou nebo exportem jakéhokoliv 3D modelu si přečti relevantní dokumenty:

- [Katalog modelů (`models/INDEX.md`)](./models/INDEX.md)
- [Kategorizace a struktura repa (`docs/CATALOG_AND_STRUCTURE.md`)](./docs/CATALOG_AND_STRUCTURE.md)
- [Profil tiskárny Bambu Lab X2D + AMS 2 Pro (`docs/PRINTER_X2D.md`)](./docs/PRINTER_X2D.md)
- [Konstrukční pravidla a tolerance (`docs/DESIGN_GUIDELINES.md`)](./docs/DESIGN_GUIDELINES.md)
- [CAD a export workflow (`docs/CAD_WORKFLOW.md`)](./docs/CAD_WORKFLOW.md)
- [AI modely, zkušenosti a postupy (`docs/AI_MODELS_AND_LESSONS.md`)](./docs/AI_MODELS_AND_LESSONS.md)
- [Workspace skill `x2d-cad-modeling` (`.agents/skills/x2d-cad-modeling/SKILL.md`)](./.agents/skills/x2d-cad-modeling/SKILL.md) – **povinný postup krok za krokem** při tvorbě nebo úpravě libovolného 3D modelu (doporučeno načíst hned na začátku, obzvlášť u rychlých/menších modelů typu `Helium` / `Hydrogen`).

---

## Závazná pravidla pro `3d-printing-portfolio`

### 1. Umístění a pojmenování modelů
- Každý model žije výhradně ve vlastní složce `models/<category>/<model-slug>/` (`kebab-case`, malá písmena, ASCII).
- Povolené kategorie: `home-and-living`, `tech-and-desk`, `workshop-and-organization`, `printer-upgrades`, `mechanical-parts`, `art-and-gifts`, `calibration`.
- Pro založení nového modelu použij skript `scripts/new-model.ps1` (nebo přesnou strukturu z `templates/model-template/`):
  - `README.md` – dokumentace modelu, tiskový profil, rozměry, stav ověření
  - `src/` – zdrojové soubory (`.py` pro `Build123d`, případně externí CAD)
  - `exports/` – finální `.step` (primárně pro Bambu Studio), `.stl` (3D náhled na GitHubu) a projektový `.3mf` z Bambu Studia (`exports/<model-slug>.3mf`)
  - `assets/` – náhledový render (`preview.png`) a fotky výtisků
- **Nikdy** neukládej volné `.stl`, `.step` nebo `.py` soubory přímo do `models/` ani do kořenů kategorií.

### 2. Hardwarové mantinely (Bambu Lab X2D + AMS 2 Pro)
- **Maximální tiskový prostor:**
  - Hlavní (levá) tryska – single mode: `256 × 256 × 260 mm`
  - Dual-nozzle / pomocná (pravá) tryska: `235.5 × 256 × 256 mm` (při použití Prime Tower počítej s rezervou)
- **Výchozí konfigurace:** `0.4 mm` tvrzené ocelové trysky, vrstva `0.20 mm`, Textured PEI podložka, **AMS 2 Pro**, materiály **PLA** a **PETG**.
- Využívej dual-nozzle architekturu (např. PLA ↔ PETG oddělovací podpůrné rozhraní s `Z distance = 0 mm` bez křížové kontaminace taveniny).
- Používej sdílené konstanty a moduly z `shared/python/x2d_constants.py` a `shared/python/primitives.py` (včetně `validate_x2d_bounds`).

### 3. Build123d & CAD Plugin (MCP-First Workflow)
- Primární CAD jádro je **Python `build123d` (OpenCASCADE)** spouštěné přes MCP nástroj **`cadquery_or_build123d_execute(engine="build123d", extra_pythonpath=["...\\shared\\python"], ...)`** z pluginu **CAD and Simulation**.
- **Nikdy** nespouštěj holý `python` v `run_command` na Windows (stub z Microsoft Store); pro ruční export z terminálu používej `scripts/build-model.ps1`, který najde izolované venv CAD pluginu.
- Vždy exportuj **`.step`** (`exports/<slug>.step` – hladké B-Rep křivky pro Bambu Studio) **i `.stl`** (`exports/<slug>.stl` – nativní interaktivní 3D prohlížeč GitHubu) a ulož render náhledu do `assets/preview.png`.
- Exportovaný `.step` ověř přes **`gemcad_check_step(file_path=..., checks=["dfm"], process="fdm", nozzle_width_mm=0.4)`** a model zobraz uživateli v živém 3D prohlížeči přes **`gemcad_viewer_open(path_or_demo=...)`**.

### 4. Verzování binárních souborů a jazyk
- Verzuj zdrojové kódy + finální `.step`, `.stl` a projektové `.3mf` soubory (bez Git LFS pro `.stl`, aby fungoval nativní 3D prohlížeč GitHubu).
- Uživatel standardně ukládá nakonfigurovaný projekt z Bambu Studia jako **`exports/<model-slug>.3mf`** vedle `.step` a `.stl` (bez vytváření další podsložky).
- **Synchronizace `.3mf` při úpravě geometrie:** Pokud model už obsahuje `exports/<model-slug>.3mf` a upravuješ jeho geometrii v `Build123d` (přegenerování `.step`/`.stl`), **nikdy `.3mf` nemaž ani nepřepisuj** a na konci vždy upozorni uživatele, aby v Bambu Studiu obnovil geometrii (*Reload from disk* / *Replace with STL/STEP*) a projekt znovu uložil, ať `.3mf` nezůstane na starší revizi.
- **Nikdy** nekomituj naslicovaný G-code (`*.gcode`, `*.gcode.3mf`).
- Dokumentace, `README.md` a work logy piš **česky**; názvy složek, souborů, identifikátory v kódu a Conventional Commit zprávy piš **anglicky**.

### 5. Definition of Done pro každou změnu modelu
1. Zdrojový `Build123d` skript v `src/` se čistě zkompiluje přes `cadquery_or_build123d_execute` bez chyb, je watertight (`boundary_half_edges == 0`) a projde `validate_x2d_bounds`.
2. Finální `.step` i `.stl` (a případně projektový `.3mf`) jsou vyexportovány do `exports/` a náhled do `assets/preview.png`.
3. Exportovaný `.step` prošel kontrolou `gemcad_check_step` bez kritických vad.
4. Soubor `models/<category>/<model-slug>/README.md` je kompletně vyplněn (účel, rozměry, tiskové doporučení pro X2D, stav ověření).
5. Centrální katalog `models/INDEX.md` je aktualizován.
6. Denní záznam je zapsán do `work-logs/YYYY-MM-DD.md` a změna je commitnuta ve formátu Conventional Commits (`<type>: <popisek>`).
7. Žádné automatické browser/E2E testování bez explicitního požadavku uživatele.
