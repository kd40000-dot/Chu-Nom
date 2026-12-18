# Alpha 9 development corpus audit

Font: ChuNomReading-0.9.0, commit `5cd53bf3c72df20418a1aeed467eb7d4c9895205`, artifact 17224430796, [successful workflow run 50291156492](https://github.com/kd40000-dot/Chu-Nom/actions/runs/50291156492). SHA-256 verified against the artifact manifest: `2fefcaa0e2a706a9d134370d4e8eadc5169fd3a90ae1a0fea08c0447efe7e1ef`. Actual generated TTF shaped with native HarfBuzz 10.2.0 (same audit program and identical input SHA-256 fingerprints as Alpha 8).

**Development comparison, not independent validation:** Alpha 9 was deliberately tuned using the Alpha 8 benchmark. See [Alpha 8 report](alpha8-report.md) for corpus sources, preparation, alignment and scoring limitations. The same 112,113 occurrences are retained.

| Metric | Alpha 8 | Alpha 9 | Difference |
| --- | ---: | ---: | ---: |
| Modern glyph coverage | 76.85% (49,080/63,867) | 85.23% (54,432/63,867) | +8.38 pp |
| Historical glyph coverage | 73.87% (35,640/48,246) | 84.31% (40,677/48,246) | +10.44 pp |
| Historical exact agreement (all scorable) | 46.85% (21,275/45,412) | 55.30% (25,112/45,412) | +8.45 pp |
| Historical exact agreement (converted/scorable) | 63.71% (21,275/33,396) | 65.58% (25,112/38,290) | +1.88 pp |
| Historical exact or other edition (all scorable) | 50.81% (23,074/45,412) | 59.87% (27,189/45,412) | +9.06 pp |
| Historical exact or other edition (converted/scorable) | 69.09% (23,074/33,396) | 71.01% (27,189/38,290) | +1.92 pp |

## Effects

- 5,352 additional modern and 5,037 additional historical syllable occurrences render (10,389 additional in total).
- 3,837 additional scorable historical positions exactly match the edition; 4,115 additional positions match the edition or the limited other-edition reference.
- Converted but disagreeing historical positions increased from 12,121 to 13,178 because many more positions are converted. Exact agreement among converted/scorable positions nevertheless rose. Neither glyph coverage nor exact agreement certifies semantic correctness.
- 111 entire historical reference lines match exactly, up from 34. Reference-opaque positions (2,834) and excluded rows (29) unchanged.
- 342 modern sentences checked under NFC/NFD, no glyph-sequence differences.
- CI passed for 3,390 defaults, 4,613 compounds and 75 context regression windows, maintaining the space-width faint hyphen and previous device vocabulary. The Android app itself was not tested.

## Per-corpus comparison

| Corpus | Occurrences | Coverage A8 | Coverage A9 | Historical exact A8 | Historical exact A9 |
| --- | ---: | ---: | ---: | ---: | ---: |
| tuecl-test | 2,047 | 79.53% | 87.05% | — | — |
| vtb-dev | 28,045 | 75.06% | 83.58% | — | — |
| vtb-test | 12,035 | 79.58% | 87.45% | — | — |
| vtb-train | 21,740 | 77.39% | 85.94% | — | — |
| chinh-phu-ngam | 2,852 | 69.95% | 80.72% | 43.42% | 52.98% |
| kieu-1872 | 22,644 | 74.18% | 84.56% | 45.06% | 53.03% |
| kieu-1902 | 22,750 | 74.05% | 84.52% | 49.00% | 57.78% |


## Next priorities

Separate genuine Vietnamese missing words from annotation tokens and abbreviations. Modern priorities include tất, dựng, quốc, tàu, trưởng, giúp, giấy and đạo. Historical priorities include kiều, xong, chiều, mối, liệu and mừng. Common disagreements such as này, mà, làm, sao, ra, thôi and biết require semantic and orthographic review, not blind replacements. For example, Alpha 9 deliberately selects 邊 rather than 边 for bên, so 99 reference positions still differ despite a documented historical alternate. Prior curated choices have not been changed.

Use an independent holdout of other genres, periods and authors before quoting general accuracy. A human review of modern contexts with ambiguous homographs remains necessary. The font cannot universally disambiguate by meaning or reliably determine the language of a token.

Per-corpus counts, input hashes, remaining gaps, and ranked disagreements: [alpha9-results.json](alpha9-results.json).
