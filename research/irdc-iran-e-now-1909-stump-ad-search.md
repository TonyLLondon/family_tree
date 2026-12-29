# IRDC search for the 1909 *Iran-e Now* Stump advertisement

27 December 2026.

Dandane / Saeed Mirsaeedi quotes an advertisement in ***Iran-e Now***, year 1, no. 25, Wednesday **6 Ramadan 1327** / **1 Mehr 1288** (about **21–23 September 1909**). The quoted text names **دکتر استمپ**, *دندان ساز باشی اعلیحضرت شاهنشاهی*, successor to *مسنن السلطنه*, on Qazakhaneh Street near the late Atabak’s stable.

## Login

Repo `.env` now holds `IRDC_USERNAME` / `IRDC_PASSWORD`. `scripts/irdc_search.py login --check` signed in as `tonylewis` through browser-fleet profile **`family-tree`**.

Logged-in file access works: *Iran-e Now* issue `01M5ARHDRNH61KTD4G2860V522` (1327/07/27 SH) returned `can_view_files: true`.

## Coverage

The IRDC title **ایران نو** (`01M4KH2AG2Y45Q710ZYBXS2ZPN`) still has **27** children. The first page of children runs from **1324/12/23** and **1327/07/27** through **1329/01/16** SH. There is no 1288 SH / 1909 issue in that list.

Logged-in searches:

| Query | Total | 1909 hit |
|-------|------:|----------|
| دکتر استمپ | 1 | no — 1303/08/14 |
| دندان ساز باشی | 0 | no |
| قزاقخانه استمپ | 0 | no |
| جانشین مسنن | 0 | no |
| استمپ | 30 | no 1288 / 1909 row on page 1 |
| مسنن السلطنه | 2 | 1345 and 1353 only |
| اشتمپ | 20 | later cluster already indexed |

A broad `ایران نو` all-pages search hit HTTP 429 after 27 pages and was stopped.

## Other holdings checked

- Dandane still shows only the masthead crop: [media/docs/dandane/elan-dandanpezeshki-irane-no-780x470.jpg](../media/docs/dandane/elan-dandanpezeshki-irane-no-780x470.jpg).
- Harvard Women’s Worlds is public (no login). A walk of collections 15158A–15158G found one item for year 1 no. **25**: **15158D2**, a clipping of page 2 (Madrisah-i ʿIfaf speech), not a full-page scan. The Stump advertisement is not on that clipping. Bundle: [qajarwomen-iran-i-naw-1327-issue-25](../sources/corpus/qajarwomen-iran-i-naw-1327-issue-25/reference.md). Year 1 no. **26** is also held as clippings (15158A2, 15158G2).
- Library of Congress holds the 1909–1911 run on microfilm (`lccn 2006204519`).
- Kajemag advertises a 455-issue JPG archive and a public sample PDF at `https://mdeljoo3.ir/mag2/irane_no.pdf`. The downloaded sample is **4 pages of year 1 no. 89** (Friday 1 Dhu al-Qa‘dah 1327 / 14 November 1909), not no. 25. No Stump advertisement is on those pages. Working copy: `manual/iran-e-now/irane_no-sample.pdf`.
- OPARS sells Vol. 1 nos. 1–110.

The newspaper page with the Stump advertisement is still unheld.

## Agent next searches

- Keep IRDC for 1921–1979 page images now that login works.
- The full 1909 run, including a full page of no. 25, remains outside IRDC and outside Harvard’s clippings: Library of Congress microfilm, OPARS, or the Kajemag 455-issue archive.
