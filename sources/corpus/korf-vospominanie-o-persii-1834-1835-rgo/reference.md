# Korf — *Vospominaniia o Persii* 1834–1835

**Author:** Baron **Fedor Fedorovich Korf** (Ф. Ф. Корф). **Language:** **Russian** (Cyrillic; 1838 printing). **Subject:** Travel memoir, Persia — **Tabriz** as European trade hub; background for [burgess-tna-persia.md](../../wishlist/burgess-tna-persia.md).

**Processing:** vault policies **foreign-primary-excerpts** and **pdf-corpus-handling**.

## Files (canonical + search)

| Role | Path |
|------|------|
| **Canonical facsimile** | [media/docs/korf-vospominanie-o-persii-1838-rgo.pdf](../../../media/docs/korf-vospominanie-o-persii-1838-rgo.pdf) — **308** pp, ~54 MiB (RGO safe-view assembly, Dec 2026). **Do not delete.** |
| **Searchable PDF** | [media/docs/korf-vospominanie-o-persii-1838-rgo-searchable.pdf](../../../media/docs/korf-vospominanie-o-persii-1838-rgo-searchable.pdf) — Tesseract **rus+eng** (OCRmyPDF). |
| **Repo text** | [extracted.pdf.md](extracted.pdf.md) — from searchable PDF (`ocrmypdf-text-layer-via-pymupdf`, Dec 2026). |

**Catalog:** [Russian Geographical Society library](https://elib.rgo.ru/handle/123456789/217375)

## Transcripts (facsimile + RU + EN)

Genealogy excerpts filed per policy **`foreign-primary-excerpts`** (PNG + RU transcription + EN translation per passage).

| Topic | Printed pp. | PDF pp. | Image | Transcription | Translation |
|-------|-------------|---------|-------|---------------|-------------|
| English route Trebizond–Erzurum; **1834** Kurdish raid | **121** | **131** | [printed-p121-trebizond-english-route.png](images/printed-p121-trebizond-english-route.png) | [transcription-tabriz-trebizond-route.ru.md](transcription-tabriz-trebizond-route.ru.md) | [translation-tabriz-trebizond-route.en.md](translation-tabriz-trebizond-route.en.md) |
| Tabriz merchants **Борджесъ, Бономъ, Бикъ**; **1834** returns | **122–123** | **132–133** | [p122](images/printed-p122-tabriz-english-merchants-1834.png) · [p123](images/printed-p123-posylin-russian-merchant-tabriz.png) | [transcription-tabriz-merchants-1834.ru.md](transcription-tabriz-merchants-1834.ru.md) | [translation-tabriz-merchants-1834.en.md](translation-tabriz-merchants-1834.en.md) |

**Pagination:** citations in tree prose prefer **printed** page numbers from the 1838 book (header on facsimile). **PDF page** = assembly index (+1 for safe-view harvest order).

## Search index (OCR text layer)

| Query | PDF pages | Notes |
|--------|-----------|--------|
| **Edward Burgess** / **Бургесс** (consul) | — | No hit. |
| **Борджесъ** | **132** | Merchant **Burgess** — see excerpt bundle above. |
| **Bonham / Beck** | **132** | **Бономъ**, **Бикъ**. |
| **Stevens / Abbott / Cormick** | — | Later period; not in this volume. |
| **Тебризъ** | **52+**, **79–140+** | City + trade chapters. |
| **консул** | **284** | Russian General Consul, Tabriz (not excerpted). |
| **холер** | **284, 295–299, 304** | Context only vs FO 1847 cholera memos. |

```bash
rg -n 'Тебриз|Борджес|англ' sources/corpus/korf-vospominanie-o-persii-1834-1835-rgo/extracted.pdf.md
```

## People

- [Edward Burgess](../../../people/edward-burgess.md) — merchant years overlap **1834** statistics.

## Optional

- [lib.ru text](http://az.lib.ru/k/korf_f_f/text_1838_vospominania_o_persii.shtml) — separate slug if cleaner Cyrillic grep needed; quotes still anchor to scan excerpts above.