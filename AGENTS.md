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

---

## Závazná pravidla pro `3d-printing-portfolio`

### 1. Umístění a pojmenování modelů
- Každý model žije výhradně ve vlastní složce `models/<category>/<model-slug>/` (`kebab-case`, malá písmena, ASCII).
- Povolené kategorie: `home-and-living`, `tech-and-desk`, `workshop-and-organization`, `printer-upgrades`, `mechanical-parts`, `art-and-gifts`, `calibration`.
- Pro založení nového modelu použij skript `scripts/new-model.ps1` (nebo přesnou strukturu z `templates/model-template/`):
  - `README.md` – dokumentace modelu, tiskový profil, rozměry, stav ověření
  - `src/` – zdrojové soubory (`.scad`, `.py`, případně externí CAD)
  - `exports/` – finální `.stl`, `.step`, případně projektové `.3mf`
  - `assets/` – náhledový render (`preview.png`) a fotky výtisků
- **Nikdy** neukládej volné `.stl` nebo `.scad` soubory přímo do `models/` ani do kořenů kategorií.

### 2. Hardwarové mantinely (Bambu Lab X2D + AMS 2 Pro)
- **Maximální tiskový prostor:**
  - Hlavní (levá) tryska – single mode: `256 × 256 × 260 mm`
  - Dual-nozzle / pomocná (pravá) tryska: `235.5 × 256 × 256 mm` (při použití Prime Tower počítej s rezervou)
- **Výchozí konfigurace:** `0.4 mm` tvrzené ocelové trysky, vrstva `0.20 mm`, Textured PEI podložka, **AMS 2 Pro**, materiály **PLA** a **PETG**.
- Využívej dual-nozzle architekturu (např. PLA ↔ PETG oddělovací podpůrné rozhraní s `Z distance = 0 mm` bez křížové kontaminace taveniny).
- Používej sdílené konstanty a moduly z `shared/openscad/x2d_constants.scad` a `shared/openscad/primitives.scad`.

### 3. OpenSCAD CLI na Windows
- Pro kompilaci a renderování z terminálu používej **VÝHRADNĚ** `"C:\Program Files (x86)\OpenSCAD\openscad.com"` (nebo skript `scripts/build-scad.ps1`).
- Při renderování PNG náhledu v OpenSCAD `2021.01` přes CLI používej příznak `--render` (výchozí OpenCSG mód na Windows padá).
- **Nikdy** nespouštěj z konzole `openscad.exe`, protože na Windows potlačuje stdout/stderr a nehlásí chyby kompilace.
- Piš kód kompatibilní s **OpenSCAD 2021.01** a ukládej `.scad` soubory jako **UTF-8 bez BOM** (na Windows PowerShell 5.1 nepoužívej `Set-Content -Encoding utf8` na `.scad` soubory!).

### 4. Verzování binárních souborů a jazyk
- Verzuj zdrojové kódy + finální `.stl`, `.step` a projektové `.3mf` soubory (bez Git LFS pro `.stl`, aby fungoval nativní 3D prohlížeč GitHubu).
- **Nikdy** nekomituj naslicovaný G-code (`*.gcode`, `*.gcode.3mf`).
- Dokumentace, `README.md` a work logy piš **česky**; názvy složek, souborů, identifikátory v kódu a Conventional Commit zprávy piš **anglicky**.

### 5. Definition of Done pro každou změnu modelu
1. Zdrojový CAD v `src/` se čistě zkompiluje bez varování a bez non-manifold geometrie.
2. Finální `.stl` (a případně `.step`/`.3mf`) je vyexportován do `exports/` a náhled do `assets/preview.png`.
3. Soubor `models/<category>/<model-slug>/README.md` je kompletně vyplněn (účel, rozměry, tiskové doporučení pro X2D, stav ověření).
4. Centrální katalog `models/INDEX.md` je aktualizován.
5. Denní záznam je zapsán do `work-logs/YYYY-MM-DD.md` a změna je commitnuta ve formátu Conventional Commits (`<type>: <popisek>`).
6. Žádné automatické browser/E2E testování bez explicitního požadavku uživatele.
