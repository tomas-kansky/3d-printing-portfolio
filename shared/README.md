# Sdílené knihovny a konstanty (`shared/`)

Centrální znovupoužitelné konstanty a parametrické stavební bloky pro modely v repozitáři.

## Obsah

- [`openscad/x2d_constants.scad`](./openscad/x2d_constants.scad) – rozměry tiskového prostoru Bambu Lab X2D, standardní tolerance, otvory pro metrické šrouby a vložky, pomocný modul `x2d_build_volume_preview(dual)`.
- [`openscad/primitives.scad`](./openscad/primitives.scad) – základní znovupoužitelná geometrie kompatibilní s OpenSCAD `2021.01` (`rounded_box`, `hollow_rounded_box`, `countersunk_hole`).
- [`python/`](./python/README.md) – rezervováno pro budoucí sdílené moduly Python Code-CAD (`build123d`).

## Použití z modelu (`models/<category>/<slug>/src/<slug>.scad`)

```openscad
include <../../../../shared/openscad/x2d_constants.scad>;
use <../../../../shared/openscad/primitives.scad>;
```
