# Agent Guidelines

Před zahájením práce a pročtením celého projektu načti kontext, globální pravidla a metodiku z centrálního repozitáře [Agentic Design Framework](https://github.com/tomas-kansky/agentic-design-framework) přes Git v konzoli (např. ověř lokální přítomnost v workspace `C:\Users\tomat\Documents\Programming Projects\agentic-design-framework` nebo stáhni pomocí `git clone --depth 1 https://github.com/tomas-kansky/agentic-design-framework.git`).

---

## Projektově specifické instrukce

Před generováním nebo úpravou jakéhokoliv 3D modelu v tomto repozitáři si vždy přečti:

1. [AGENTS.md](./AGENTS.md) – hlavní pravidla, MCP-first `Build123d` workflow a Definition of Done
2. [docs/PRINTER_X2D.md](./docs/PRINTER_X2D.md) – přesné limity, dual-nozzle architektura a PLA/PETG workflow pro Bambu Lab X2D + AMS 2 Pro
3. [docs/DESIGN_GUIDELINES.md](./docs/DESIGN_GUIDELINES.md) – tolerance, otvory pro šrouby/vložky, síly stěn a DFAM zásady
4. [docs/CATALOG_AND_STRUCTURE.md](./docs/CATALOG_AND_STRUCTURE.md) – taxonomii 7 kategorií a pojmenování
5. [docs/CAD_WORKFLOW.md](./docs/CAD_WORKFLOW.md) – `Build123d` (OpenCASCADE), `gemcad_check_step`, `gemcad_viewer_open` a práce s Bambu Studio
6. [docs/AI_MODELS_AND_LESSONS.md](./docs/AI_MODELS_AND_LESSONS.md) – přehled dosavadních poznatků a doporučených AI modelů
7. [.agents/skills/x2d-cad-modeling/SKILL.md](./.agents/skills/x2d-cad-modeling/SKILL.md) – povinný runbook krok za krokem (včetně `references/build123d-patterns.md` s ověřenými recepty)
