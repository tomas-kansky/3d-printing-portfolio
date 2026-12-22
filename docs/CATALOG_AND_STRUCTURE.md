# Kategorizace a struktura repozitáře

Cílem této struktury je udržet portfolio přehledné i při desítkách až stovkách modelů, aniž by vznikaly příliš hluboké nebo nepřehledné složky.

---

## 1. Doménové kategorie (`models/`)

| Složka | Co sem patří | Co sem NEpatří |
| :--- | :--- | :--- |
| `home-and-living` | Byt, kuchyně, koupelna, předsíň, květináče, věšáky, bytové doplňky | Držáky do dílny (`workshop-and-organization`) |
| `tech-and-desk` | Stojánky na telefon/sluchátka/notebook, držáky kabelů, krabičky na ESP32/RPi, stolní organizéry | Bytové dekorace bez technické funkce |
| `workshop-and-organization` | Úložné boxy, pořadače šroubků, držáky nářadí, modulární systémy (např. Gridfinity, Multiboard) | Doplňky přímo na tiskárnu (`printer-upgrades`) |
| `printer-upgrades` | Vše speciálně pro **Bambu Lab X2D** a **AMS 2 Pro** (koše na odpad, držáky cívek, organizéry trysek, vodítka) | Testovací výtisky (`calibration`) |
| `mechanical-parts` | Funkční náhradní díly, adaptéry, příruby, panty, spojky, ozubená kola, opravné díly | Kompletní bytové nebo stolní gadgety |
| `art-and-gifts` | Dekorace, sošky, litofany, dárky, sezónní a tematické modely | Čistě funkční držáky a nářadí |
| `calibration` | Testy tolerancí, průtoku, mostů, teploty, přepínání trysek, PLA↔PETG podpor | Finální užitkové modely |

### Pravidlo pro hraniční případy
1. Pokud je model určen výslovně pro **X2D / AMS 2 Pro** → vždy `printer-upgrades`.
2. Pokud je model primárně **náhradní součástka nebo převodní adaptér** → `mechanical-parts`.
3. Pokud jde o **elektroniku, kabely nebo pracovní stůl** → `tech-and-desk`.
4. Při nerozhodném stavu zvol kategorii podle toho, **kde model v praxi leží/slouží**.

---

## 2. Jak strukturu škálovat na stovky modelů

- **Do ~40 modelů v kategorii:** Plochá struktura `models/<category>/<model-slug>/`.
- **Jakmile ucelená rodina přesáhne ~10 modelů** (např. vlastní sada Gridfinity boxů nebo modulární systém na zeď), seskup je do jedné podkolekce:
  `models/<category>/<sub-collection>/<model-slug>/`
  *(příklad: `models/workshop-and-organization/gridfinity/screwdriver-bin/`)*.
- **Nevytvářej** prázdné podkolekce dopředu – vždy až když jich reálně začne přibývat.
- Hlavní bod pro vyhledávání podle materiálu, stavu a účelu je centrální tabulka v [`models/INDEX.md`](../models/INDEX.md).

---

## 3. Anatomie složky modelu

Každý model má identickou strukturu (zakládej přes `scripts/new-model.ps1`):

```text
models/<category>/<model-slug>/
├── README.md        # Karta modelu: účel, rozměry, profil tisku pro X2D, stav
├── src/             # Zdrojové soubory (.py pro Build123d, externí CAD)
├── exports/         # Finální soubory k tisku (.stl, .step, projektový .3mf)
└── assets/          # Náhledový render (preview.png) a fotografie výtisku
```

### Konvence pojmenování
- **Složka modelu (`<model-slug>`):** malá anglická písmena, číslice a pomlčky (`kebab-case`, ASCII bez diakritiky).
  - ✅ `desk-cable-clip`, `x2d-poop-chute`, `tolerance-gauge-v1`
  - ❌ `DrzakNaSluchatka`, `my model (final)_v2`
- **Jednodílný export:** `<model-slug>.stl` (případně `<model-slug>.step`, `<model-slug>.3mf`).
- **Vícedílný export:** `<model-slug>-<part>.stl` (např. `sensor-case-bottom.stl`, `sensor-case-lid.stl`) + společný projekt `<model-slug>.3mf`.
- **Verzování:** Nezakládej složky `-v2-final-final`. Geometrické změny verzuje Git; novou složku zakládej jen pro zásadně jinou variantu modelu.

---

## 4. Životní cyklus a stavy v `models/INDEX.md`

| Stav | Význam |
| :--- | :--- |
| `📝 Draft` | Rozpracovaný návrh, zatím nepřipravený k finálnímu tisku |
| `📦 Ready to Print` | Kód zkompilován, `.stl` vyexportován a zkontrolován, čeká na fyzický test |
| `✅ Verified on X2D` | Úspěšně vytištěno a ověřeno na Bambu Lab X2D (v `README.md` zapsán výsledek a foto) |
| `🔧 Needs Revision` | Po tisku zjištěn nedostatek (tolerance, tuhost, orientace), plánuje se úprava |
