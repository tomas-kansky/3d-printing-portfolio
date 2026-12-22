# Sdílené knihovny a konstanty (`shared/`)

Centrální znovupoužitelné konstanty a parametrické stavební bloky pro modely v repozitáři.

## Obsah

- [`python/x2d_constants.py`](./python/x2d_constants.py) – rozměry tiskového prostoru Bambu Lab X2D, standardní tolerance, tloušťky stěn, otvory pro metrické šrouby a vložky.
- [`python/primitives.py`](./python/primitives.py) – základní znovupoužitelné `Build123d` moduly (`rounded_tray`, `validate_x2d_bounds`).

## Použití v modelu

```python
from x2d_constants import WALL_STRUCTURAL, CLEARANCE_SNUG, M3_CLEAR
from primitives import rounded_tray, validate_x2d_bounds
```
