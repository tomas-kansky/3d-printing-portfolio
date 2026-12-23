# CAD a export workflow (`Build123d` + Bambu Studio)

Tento dokument popisuje celý proces od zadání modelu až po kontrolu geometrie, export souborů pro **Bambu Studio** a verzování na GitHubu.

---

## 1. Primární workflow: Python `build123d` (OpenCASCADE) + CAD & Simulation plugin

Modelování probíhá v plnohodnotném B-Rep strojařském jádru **OpenCASCADE (`cadquery-ocp` + `build123d`)**, které běží v izolovaném Python prostředí spravovaném pluginem **CAD and Simulation**:

- **Izolované venv:** `%USERPROFILE%\.gemini\antigravity\plugin_data\cad\venv\Scripts\python.exe`
- **Hlavní výhody:** plynulá zaoblení a zkosení (*fillets & chamfers*), přesné závity, kontrola průniků a napojení sestav, nativní export **`.step`** (čisté oblouky bez trojúhelníkové sítě) i **`.stl`** (náhled na GitHubu).

### Založení nového modelu
```powershell
.\scripts\new-model.ps1 -Category tech-and-desk -Slug phone-stand -Title "Stojánek na telefon"
```
Skript založí složku `models/tech-and-desk/phone-stand/` ze šablony `templates/model-template/` a připraví `src/phone-stand.py` napojený na `shared/python/`.

### MCP-First workflow (běžná práce s AI)
1. **Generování / úprava geometrie:** `cadquery_or_build123d_execute(engine="build123d", extra_pythonpath=["...\\shared\\python"], ...)`
   - Exportuje `.step` i `.stl` do `exports/` a vyrenderuje kontrolní náhledy (případně i řez `section_plane="quarter"`).
2. **Automatická kontrola tisknutelnosti (DFM):** `gemcad_check_step(file_path=..., checks=["dfm"], process="fdm", nozzle_width_mm=0.4)`
   - Ověří validitu B-Rep těles, tloušťky stěn, převisy, případné kolize a plovoucí díly.
3. **Živá kontrola ve 3D:** `gemcad_viewer_open(path_or_demo=...)`
   - Otevře vygenerovaný `.step` nebo `.stl` přímo v postranním panelu Antigravity (s možností řezu nebo porovnání dvou revizí přes `compare_with`).
4. **Standardní díly (COTS):** `cots_search_and_fetch_part` / vestavěný `maker_cots` (šrouby ISO, matice, ložiska, mosazné vložky, senzory).

### Samostatný export z terminálu (volitelné)
Pokud si upravíš parametry v `src/<slug>.py` ručně, spusť:
```powershell
.\scripts\build-model.ps1 -ScriptPath "models\tech-and-desk\phone-stand\src\phone-stand.py"
```
*(Skript automaticky vyhledá izolované CAD venv a přidá `shared/python/` do `PYTHONPATH` – nikdy nespouštěj holý `python`.)*

### Konvence pro psaní `Build123d` skriptů
1. **Parametry v horní části souboru** (konstanty v `UPPER_SNAKE_CASE`, všechny rozměry v `mm`).
2. **Sdílené konstanty a kontrola rozměrů X2D:**
   ```python
   from x2d_constants import BED_CHAMFER, WALL_STRUCTURAL
   from primitives import rounded_tray, validate_x2d_bounds
   ```
3. **Stabilní pořadí operací:** Nejprve vytvoř hlavní těleso a otvory, **`fillet` a `chamfer` aplikuj až nakonec** a vždy dodržuj poloměr menší než polovina nejkratší přilehlé hrany.
4. **Spodní hrana na Textured PEI:** Používej `BED_CHAMFER` (`0.6 mm`, `45°`) místo spodního zaoblení.
5. **Dual-nozzle / vícedílné modely:** Při exportu více samostatných dílů ukládej `<slug>-<part>.step` / `<slug>-<part>.stl` a volitelně společnou sestavu `<slug>.3mf`.

---

## 2. Workflow s Bambu Studio

1. Otevři vyexportovaný **`.step`** z `models/<category>/<slug>/exports/` v **Bambu Studio** (upřednostni `.step` před `.stl` kvůli plynulosti kruhových ploch a přesnějšímu krájení).
2. Nastav tiskárnu **Bambu Lab X2D**, podložku **Textured PEI**, filamenty z **AMS 2 Pro** a případně role trysek (včetně PLA↔PETG rozhraní z [PRINTER_X2D.md](./PRINTER_X2D.md)).
3. Po nastavení tisku / naslicování ulož **projektový soubor** přes `Ctrl + S` (*Save Project*) rovnou do **`exports/<model-slug>.3mf`** vedle `.step` a `.stl` (**ano, verzuje se v Gitu!** – uchová profil, orientaci, podpory i přiřazení barev).
4. **Když později upravíš geometrii v `src/<slug>.py`:** `.3mf` soubor nemaž ani nepřepisuj. V Bambu Studiu otevři existující `exports/<model-slug>.3mf`, aktualizuj geometrii (*Reload from disk* nebo pravým tlačítkem *Replace with STL/STEP* a vyber nový `.step`) a projekt znovu ulož.
5. **Nikdy neukládej do Gitu naslicované soubory `*.gcode` ani `*.gcode.3mf`** (jsou automaticky blokovány přes `.gitignore`).

---

## 3. Verzování binárních souborů na GitHubu

| Typ souboru | V Gitu? | Git LFS? | Důvod |
| :--- | :--- | :--- | :--- |
| `*.py`, `*.ps1`, `*.md` | ✅ Ano | Ne | Zdrojová pravda a dokumentace |
| `*.step`, `*.stp` | ✅ Ano | Ne | Přesný B-Rep CAD formát pro Bambu Studio i další úpravy |
| `*.stl` | ✅ Ano | **Ne** | Nativní interaktivní 3D prohlížeč přímo na GitHubu |
| `*.3mf` (projektový soubor) | ✅ Ano | Ne | Uložené nastavení pro X2D / AMS 2 Pro |
| `assets/*.png`, `*.jpg`, `*.webp` | ✅ Ano | Ne | Náhledy a fotky reálných výtisků |
| `*.gcode`, `*.gcode.3mf` | ❌ Ne | — | Generovaný výstup specifický pro konkrétní tiskovou dávku |
