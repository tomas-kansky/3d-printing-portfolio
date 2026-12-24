# 3D Printing Portfolio

Osobní portfolio parametrických 3D modelů vytvářených pomocí **Build123d (OpenCASCADE)** a AI-asistovaného návrhu, optimalizované pro dual-nozzle tiskárnu **Bambu Lab X2D**.

> Exportované `.step` modely zajišťují přesné oblouky v **Bambu Studio** a `.stl` soubory lze prohlížet přímo v interaktivním 3D prohlížeči GitHubu. Zdrojové Python skripty (`.py`) umožňují upravit libovolný rozměr během pár sekund.

---

## 🖨️ Tisková sestava

| Parametr | Hodnota |
| :--- | :--- |
| **Tiskárna** | Bambu Lab X2D (CoreXY, Dual-Nozzle, aktivně vyhřívaná komora do 65 °C) |
| **Tiskový prostor** | `256 × 256 × 260 mm` (hlavní tryska) / `235.5 × 256 × 256 mm` (dual-nozzle) |
| **Trysky a podložka** | `0.4 mm` tvrzená ocel (levá direct-drive + pravá Bowden), Textured PEI |
| **Multi-material** | AMS 2 Pro |
| **Aktuální filamenty** | PLA, PETG (včetně dual-nozzle PLA ↔ PETG oddělovacích podpor) |
| **Primární CAD workflow** | Python **`build123d`** (OpenCASCADE) přes plugin **CAD and Simulation** → `.step` + `.stl` |

Podrobné technické specifikace a ověřené nastavení sliceru najdeš v [docs/PRINTER_X2D.md](./docs/PRINTER_X2D.md).

---

## 📂 Kategorie modelů

Kompletní přehled všech hotových i rozpracovaných modelů vede centrální katalog [models/INDEX.md](./models/INDEX.md).

| Kategorie | Co sem patří |
| :--- | :--- |
| [`home-and-living`](./models/home-and-living/README.md) | Praktické doplňky do bytu, kuchyně, koupelny a interiéru |
| [`tech-and-desk`](./models/tech-and-desk/README.md) | Držáky, organizéry kabelů, stojánky na elektroniku a pracovní stůl |
| [`workshop-and-organization`](./models/workshop-and-organization/README.md) | Krabičky, držáky nářadí, modulární systémy (např. Gridfinity) |
| [`printer-upgrades`](./models/printer-upgrades/README.md) | Doplňky a držáky pro Bambu Lab X2D a AMS 2 Pro |
| [`mechanical-parts`](./models/mechanical-parts/README.md) | Náhradní díly, adaptéry, panty, spojky a technické součásti |
| [`art-and-gifts`](./models/art-and-gifts/README.md) | Dekorace, sezónní modely, dárky a figurky |
| [`calibration`](./models/calibration/README.md) | Testovací výtisky pro tolerance, proudění, mosty a filamenty |

---

## 🗂️ Struktura repozitáře

```text
3d-printing-portfolio/
├── .agents/skills/       # Workspace skill x2d-cad-modeling (runbook pro AI agenty)
├── docs/                 # Znalostní báze (X2D, DFAM pravidla, taxonomie, CAD workflow)
├── models/               # Katalogizované 3D modely rozdělené do 7 kategorií
│   ├── INDEX.md          # Centrální přehledová tabulka všech modelů
│   └── <category>/<model-slug>/
│       ├── README.md     # Karta modelu, rozměry a tiskové doporučení
│       ├── src/          # Zdrojový Build123d kód (.py)
│       ├── exports/      # Exporty (.step, .stl, projektové .3mf)
│       └── assets/       # Náhledový render a fotografie výtisků
├── shared/               # Sdílené konstanty a parametrické knihovny
│   └── python/           # x2d_constants.py, primitives.py
├── templates/            # Šablona pro zakládání nových modelů
├── scripts/              # Automatizace (new-model.ps1, build-model.ps1)
└── work-logs/            # Denní záznamy prací (Agentic Design Framework)
```

---

## ⚡ Rychlý start

### Založení nového modelu
```powershell
.\scripts\new-model.ps1 -Category tech-and-desk -Slug headphone-stand -Title "Stojánek na sluchátka"
```

### Export `.step` a `.stl` z terminálu (volitelné – AI exportuje přímo přes MCP)
```powershell
.\scripts\build-model.ps1 -ScriptPath "models\tech-and-desk\headphone-stand\src\headphone-stand.py"
```

---

## 📚 Dokumentace

- [Profil tiskárny Bambu Lab X2D (`docs/PRINTER_X2D.md`)](./docs/PRINTER_X2D.md)
- [Konstrukční pravidla a tolerance (`docs/DESIGN_GUIDELINES.md`)](./docs/DESIGN_GUIDELINES.md)
- [Kategorizace a škálování repa (`docs/CATALOG_AND_STRUCTURE.md`)](./docs/CATALOG_AND_STRUCTURE.md)
- [Build123d a Bambu Studio workflow (`docs/CAD_WORKFLOW.md`)](./docs/CAD_WORKFLOW.md)
- [AI modely, zkušenosti a postupy (`docs/AI_MODELS_AND_LESSONS.md`)](./docs/AI_MODELS_AND_LESSONS.md)
- [Workspace skill `x2d-cad-modeling` (`.agents/skills/x2d-cad-modeling/SKILL.md`)](./.agents/skills/x2d-cad-modeling/SKILL.md)

---

## ⚖️ Licence

Tento repozitář používá duální licenci ([LICENSE](./LICENSE)):
- **Kód a parametrické skripty** (`*.py`, `*.ps1`, `shared/`, `scripts/`): **MIT License**
- **3D modely, geometrie, tiskové profily a obrázky** (`*.step`, `*.stl`, `*.3mf`, náhledy): **CC BY-NC-SA 4.0** (volné sdílení a úpravy s uvedením autora, nekomerční využití, zachování licence)

---

## 🤖 Agentic Design Framework

Před zahájením práce a pročtením projektu načti kontext a pravidla z centrálního repozitáře [Agentic Design Framework](https://github.com/tomas-kansky/agentic-design-framework) přes Git v konzoli.
