# Konstrukční pravidla a tolerance (DFAM)

Praktická pravidla pro návrh 3D tištěných dílů (**Design for Additive Manufacturing**) optimalizovaná pro **Bambu Lab X2D** s **`0.4 mm` tryskou** a výchozí vrstvou **`0.20 mm`** (šířka extrudované čáry cca `0.42 mm`).

---

## 1. Doporučené vůle a lícování

Hodnoty vyjadřují **radiální vůli na jednu stranu** (např. při mezeře `0.15 mm` má otvor průměr větší o `0.30 mm` než čep).

| Typ spoje | Vůle na stranu | Rozdíl průměrů / šířky | Použití |
| :--- | :--- | :--- | :--- |
| **Press-fit** (lisovaný) | `0.05 – 0.10 mm` | `+0.10 – 0.20 mm` | Ložiska, trvalé čepy, zarážky |
| **Snug-fit** (těsný zasouvací) | `0.15 mm` | `+0.30 mm` | Víčka krabiček, pevné zacvakávací díly |
| **Sliding-fit** (posuvný) | `0.20 – 0.25 mm` | `+0.40 – 0.50 mm` | Šuplíky, vodítka, snadno odnímatelné kryty |
| **Print-in-place** (pohyblivý kloub) | `0.30 – 0.35 mm` | `+0.60 – 0.70 mm` | Panty, ozubená soukolí, klouby tištěné vcelku |

> V `Build123d` skriptech používej připravené konstanty ze `shared/python/x2d_constants.py` (`CLEARANCE_PRESS`, `CLEARANCE_SNUG`, `CLEARANCE_SLIDE`, `CLEARANCE_PIP`).

---

## 2. Otvory pro metrický spojovací materiál

| Závit | Průchozí otvor (volný) | Samočinný otvor do plastu | Kapsa pro šestihrannou matici (klíč + vůle) | Mosazná vložka (heat-set) |
| :--- | :--- | :--- | :--- | :--- |
| **M2** | `2.3 mm` | `1.7 – 1.8 mm` | `4.2 – 4.3 mm` | — |
| **M2.5** | `2.8 mm` | `2.2 mm` | `5.2 – 5.3 mm` | — |
| **M3** | `3.4 mm` | `2.7 – 2.8 mm` | `5.7 – 5.8 mm` | `4.0 – 4.2 mm` (návod vložky!) |
| **M4** | `4.5 mm` | `3.6 – 3.7 mm` | `7.2 – 7.3 mm` | `5.6 – 5.8 mm` (návod vložky!) |
| **M5** | `5.5 mm` | `4.5 mm` | `8.2 – 8.3 mm` | — |

- U mosazných vložek vždy ponech okolo díry dostatek masa stěny (min. `1.6 – 2.0 mm` kolem obvodu vložky).
- Pro matice vkládané za tisku přidej do README modelu pauzu ve konkrétní vrstvě a malou vůli v ose Z (`+0.2 mm`).

---

## 3. Síla stěn, podlah a horních ploch

- **Minimální rozumná stěna:** `1.25 mm` (3 perimetry při `0.42 mm` šířce čáry – tenké přepážky, lehké organizéry).
- **Standardní konstrukční stěna:** `1.65 – 2.50 mm` (4–6 perimetrů – držáky, krabičky, funkční díly).
- **Výška podlahy a stropů:** vždy násobky vrstvy **`0.20 mm`** (např. `0.8 mm`, `1.2 mm`, `1.6 mm`, `2.0 mm`).
- **Pevnost určují hlavně perimetry, ne výplň:** Pro nosné díly raději zvyš počet perimetrů (`4–6`) než hustotu infillu nad `25–30 %`.

---

## 4. Hrany, převisy a otvory ve svislé stěně

- **Spodní hrana na podložce (Textured PEI):** Používej **`45°` zkosení (chamfer) `0.4 – 0.8 mm`**, **NIKOLIV** zaoblení (fillet). Zaoblení na první vrstvě vytváří strmý převis se špatnou kvalitou povrchu a umocňuje efekt „sloní nohy“.
- **Vertikální XY hrany a horní hrany:** Bez omezení používej zaoblení (fillet `1–5 mm`) – snižuje koncentraci napětí a vypadá profesionálně.
- **Převisy bez podpor:** Navrhuj ideálně do **`45°`**, krátké úseky do `50°`.
- **Vodorovné díry ve svislé stěně (`> Ø 6 mm`):** Použij profil kapky (*teardrop*) nebo nahoře zploštělý mostík, aby se horní hrana díry neprověsila.
- **Dual-nozzle podpory:** Pokud převis nevyhnutelně přesahuje `50°` a je vyžadována hladká plocha, využij na X2D oddělovací rozhraní **PLA ↔ PETG** (`Z = 0 mm`) dle [PRINTER_X2D.md](./PRINTER_X2D.md).

---

## 5. Orientace tisku a pevnost vrstev

- **Anizotropie:** Výtisk je nejslabší v tahu kolmo na vrstvy (osa **Z**).
- **Háčky, klipy, držáky a panty:** Vždy je orientuj tak, aby ohybové/tahové síly běžely **podél vrstev** (rovina XY), nikoliv napříč vrstvami (Z-peel).
- Pokud musíš tisknout díl na výšku, zvaž jeho rozdělení na dva díly se zámkem nebo šroubovým spojem.

---

## 6. Volba materiálu: PLA vs PETG

| Kritérium | PLA | PETG |
| :--- | :--- | :--- |
| **Kvalita detailu a snadnost tisku** | Vynikající (minimální stringing) | Velmi dobrá (citlivější na vlhkost a stringing) |
| **Tuhost** | Vysoká (křehčí při rázu) | Nižší (pružnější, odolnější proti prasknutí) |
| **Dlouhodobé zatížení / pružné klipy** | Nevhodné (podléhá tečení – *creep*) | **Výrazně lepší** |
| **Teplotní odolnost** | Nízká (~`50–55 °C`, nenechávat v autě) | Vyšší (~`70–80 °C`) |
| **Vhodné použití** | Stolní organizéry, dekorace, prototypy, držáky v bytě | Háčky, klipy, díly do koupelny/dílny/ven, doplňky k tiskárně |
