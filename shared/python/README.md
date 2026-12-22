# Sdílené Python moduly (`shared/python/`)

Sdílené konstanty a parametrické stavební bloky pro **Build123d (OpenCASCADE)**.

## Obsah

- [`x2d_constants.py`](./x2d_constants.py) – rozměry tiskového prostoru Bambu Lab X2D, standardní vůle, tloušťky stěn, otvory pro metrické šrouby a mosazné vložky.
- [`primitives.py`](./primitives.py) – pomocné moduly `rounded_tray(...)` (krabička/miska se sraženou spodní hranou pro Textured PEI) a `validate_x2d_bounds(...)` (kontrola limitů X2D).
- [`__init__.py`](./__init__.py) – přehledný re-export konstant a funkcí.

## Použití z modelu (`models/<category>/<slug>/src/<slug>.py`)

Při spouštění přes MCP nástroj `cadquery_or_build123d_execute` předej `extra_pythonpath: ["c:\\Users\\tomat\\Documents\\Programming Projects\\3d-printing-portfolio\\shared\\python"]`, nebo použij skript `scripts/build-model.ps1`, který `PYTHONPATH` nastaví automaticky.

```python
from x2d_constants import WALL_STRUCTURAL
from primitives import rounded_tray, validate_x2d_bounds
```
