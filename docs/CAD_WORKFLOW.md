# CAD a export workflow

Tento dokument popisuje celý proces od zadání modelu až po export souborů pro **Bambu Studio** a verzování na GitHubu.

---

## 1. Primární workflow: OpenSCAD `2021.01`

Lokálně je nainstalován **OpenSCAD 2021.01** (`C:\Program Files (x86)\OpenSCAD\`).

### ⚠️ Důležité pravidlo pro Windows CLI
- **VŽDY** spouštěj konzolovou binárku **`openscad.com`** (nikoliv `openscad.exe`, která na Windows potlačuje chybový výstup do terminálu).
- Při renderování PNG z příkazové řádky na Windows vždy používej příznak **`--render`** (výchozí OpenCSG `--preview` mód v OpenSCAD `2021.01` padá s chybou `0xC0000005`).
- Soubory `.scad` ukládej v kódování **UTF-8 bez BOM** (v PowerShellu 5.1 nepoužívej `Set-Content -Encoding utf8` na `.scad` soubory).

### Založení nového modelu
```powershell
.\scripts\new-model.ps1 -Category tech-and-desk -Slug phone-stand -Title "Stojánek na telefon"
```
Skript automaticky založí kompletní složku z `templates/model-template/` a předvyplní funkční relativní importy na sdílené knihovny `shared/openscad/`.

### Kompilace do STL a generování náhledu PNG
```powershell
.\scripts\build-scad.ps1 -ScadFile "models\tech-and-desk\phone-stand\src\phone-stand.scad"
```
Skript:
1. Najde `openscad.com`.
2. Vyexportuje `exports/<nazev>.stl`.
3. Vyrenderuje izometrický náhled do `assets/preview.png` (`1200×900`).

### Konvence pro psaní `.scad` kódů (OpenSCAD `2021.01`)
1. **Parametry nahoře** s krátkými komentáři pro Customizer (`// [mm]`).
2. **Rozlišení křivek:** `$fn = $preview ? 48 : 128;` (rychlý náhled vs hladký finální export).
3. **Boolean přesah (`EPS`):** Vždy používej `EPS = 0.02;` z `x2d_constants.scad` při `difference()`, aby nevznikal *z-fighting* ani *non-manifold* síť.
4. **Kontrola velikosti na X2D podložce:** Pro rychlou vizuální kontrolu lze zavolat `x2d_build_volume_preview(dual = false);` (používá modifikátor `%`, takže se nikdy nevyexportuje do STL).
5. **Sdílené knihovny:** V modelu v `models/<category>/<slug>/src/` používej relativní cesty:
   ```openscad
   include <../../../../shared/openscad/x2d_constants.scad>;
   use <../../../../shared/openscad/primitives.scad>;
   ```
6. **Kompatibilita:** Nepoužívej syntaxi přidanou až po verzi `2021.01` (např. `manifold` backend nebo nové experimentální funkce z Nightly buildů).

---

## 2. Volitelný workflow: Python Code-CAD (`build123d`)

Kdy přejít pro konkrétní model z OpenSCAD na Python **`build123d`**:
- Potřebuješ složitá variabilní zaoblení (*fillet* / *chamfer* na zakřivených hranách).
- Navrhuješ přesné závity, *loft*, *sweep* nebo organičtější tvary.
- Chceš nativní **BREP `.step`** export (přesnější křivky než síťovaný `.stl`, Bambu Studio `.step` přímo importuje).

Požadavek pro budoucí spuštění: na stroji je nainstalován **Python 3.11.9**. Virtuální prostředí `.venv/` je v `.gitignore`:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install build123d
```
Sdílené Python pomocné moduly pak patří do `shared/python/`.

---

## 3. Workflow s Bambu Studio

1. Otevři vyexportovaný `.stl` nebo `.step` z `models/<category>/<slug>/exports/` v **Bambu Studio**.
2. Nastav tiskárnu **Bambu Lab X2D**, podložku **Textured PEI**, filamenty z **AMS 2 Pro** a případně role trysek (včetně PLA↔PETG rozhraní z [PRINTER_X2D.md](./PRINTER_X2D.md)).
3. Pokud model vyžaduje specifické orientace, modifikátory, pauzu pro vložení matice nebo přiřazení barev, ulož **projektový soubor** jako `exports/<model-slug>.3mf` (**ano, verzuje se v Gitu!**).
4. **Nikdy neukládej do Gitu naslicované soubory `*.gcode` ani `*.gcode.3mf`** (jsou automaticky blokovány přes `.gitignore`).

---

## 4. Verzování binárních souborů na GitHubu

| Typ souboru | V Gitu? | Git LFS? | Důvod |
| :--- | :--- | :--- | :--- |
| `*.scad`, `*.py`, `*.ps1`, `*.md` | ✅ Ano | Ne | Zdrojová pravda a dokumentace |
| `*.stl` | ✅ Ano | **Ne** | Nativní interaktivní 3D prohlížeč přímo na GitHubu |
| `*.step`, `*.stp` | ✅ Ano | Ne | Přesný CAD formát pro úpravy i Bambu Studio |
| `*.3mf` (projektový soubor) | ✅ Ano | Ne | Uložené nastavení pro X2D / AMS 2 Pro |
| `assets/*.png`, `*.jpg`, `*.webp` | ✅ Ano | Ne | Náhledy a fotky reálných výtisků |
| `*.gcode`, `*.gcode.3mf` | ❌ Ne | — | Generovaný výstup specifický pro konkrétní tiskovou dávku |
