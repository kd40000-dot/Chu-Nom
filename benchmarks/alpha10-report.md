# Alpha 10 orthography and context audit

Font version: 0.10.0, commit `f2bcfcaea504f56abd35ba36e98e8d1bfb742d4e`, artifact 17274269015, [successful workflow run 50404950485](https://github.com/kd40000-dot/Chu-Nom/actions/runs/50404950485). SHA-256 verified against the artifact manifest: `46d2b5e7472f330d53d8fe6d2462ae279cc9b5080afedf4eecaee577a639df6b`. Both actual TTFs shaped with native HarfBuzz 10.2.0; policy registry revision 1.1 used for both.

## Development benchmark

The 112,113 occurrences cover the original four modern files (all four SHA-256 fingerprints exactly match Alpha 9's archived metrics), two Kiều editions and Chinh phụ ngâm. Historical text was reconstructed from retrieved copies of the same editions, with matching row/token/scorable counts but differing JSONL hashes and small baseline output differences (Alpha 9: 40,666 historical conversions vs previous 40,677; 25,107 exact vs previous 25,112). Both fonts were rerun on identical reconstructed inputs: use the following paired comparison rather than subtracting the previous report.

| Metric | Alpha 9 | Alpha 10 | Difference |
| --- | ---: | ---: | ---: |
| Modern glyph coverage | 85.23% (54,432/63,867) | 85.67% (54,713/63,867) | +0.44 pp |
| Historical glyph coverage | 84.29% (40,666/48,246) | 84.39% (40,717/48,246) | +0.11 pp |
| Historical exact agreement (all scorable) | 55.29% (25,107/45,412) | 56.78% (25,785/45,412) | +1.49 pp |
| Exact or documented variant (all scorable) | 60.14% (27,313/45,412) | 60.40% (27,428/45,412) | +0.25 pp |
| Exact or documented variant (converted/scorable) | 71.35% | 71.56% | +0.21 pp |
| Exact, documented variant or other edition (all scorable) | 63.82% | 64.09% | +0.27 pp |

The 678 additional exact matches are mostly standardized spellings; only 115 additional positions meet the exact-or-documented-variant criterion. 74 fewer disagreements remain unresolved (9,299 to 9,225); this is not a count of verified semantic errors. 28 more complete lines match (111 to 139). No NFC/NFD shaping differences across 342 sampled modern sentences. All 23 contextual review cases now render the preferred character; Alpha 9 had 15 preferred, 5 valid variants, 3 wrong-sense selections. This reviewed fixture is a development regression test, not a held-out accuracy estimate.

## New independent historical holdout

After the font changes were committed, retrieve a separate work, Nguyễn Đình Chiểu's Lục Vân Tiên, 1916 Nôm edition (Wikisource [I](https://vi.wikisource.org/wiki/Lục_Vân_Tiên_(bản_Nôm_1916)/I), [II](https://vi.wikisource.org/wiki/Lục_Vân_Tiên_(bản_Nôm_1916)/II), [III](https://vi.wikisource.org/wiki/Lục_Vân_Tiên_(bản_Nôm_1916)/III), [IV](https://vi.wikisource.org/wiki/Lục_Vân_Tiên_(bản_Nôm_1916)/IV)). Take the first relatively consistently aligned spans of 164, 144, 16 and 60 rows, respectively; verify anchors by reading corresponding source columns and discard other sections with uncertain alignment. Remove editorial notes/printed numbers. This is a limited, manually spot-checked holdout, not an exhaustive independent transcription of the entire work. Two rows fail the strict alignment checks, 382 lines and 2,672 syllables remain, 214 opaque reference characters are excluded. Both fonts are frozen for this comparison.

| Metric | Alpha 9 | Alpha 10 | Difference |
| --- | ---: | ---: | ---: |
| Glyph coverage | 87.16% (2,329/2,672) | 87.24% (2,331/2,672) | +0.07 pp |
| Exact agreement | 54.07% (1,329/2,458) | 55.09% (1,354/2,458) | +1.02 pp |
| Exact or documented variant | 56.51% (1,389/2,458) | 56.71% (1,394/2,458) | +0.20 pp |
| Exact or documented variant (converted/scorable) | 64.88% | 65.05% | +0.17 pp |

Five additional accepted reference positions on the holdout; no broad claim about contextual accuracy in modern Vietnamese is supported by this limited result. Both sets remain literary poetry. Do not tune against this holdout and then present it as an independent estimate.

## Build and regression results

- 3,397 standalone defaults and 4,626 compound entries; 83 context regression windows passed by actual HarfBuzz shaping. Eleven individual Alpha 10 rule evidence records; seven added defaults and four changed defaults. Registry: 17 spelling groups, 34 explicitly directed acceptance pairs, 23 reviewed context cases. Orthography workflow passed.
- Faint hyphen maintains ordinary-space advance; Smart Book app and independent fallback behavior unchanged. Device testing remains required.
- The distinction between current preferred, accepted alternative, other edition, and unresolved disagreement is deliberately retained. A font cannot perform language identification or universal meaning-based disambiguation.
- More source review (100 legacy curated defaults still need individual review) and a genuinely independent modern sentence-level semantic benchmark are the next priorities.

Source corpora and preparation: see [Alpha 8 report](alpha8-report.md). The reconstructed historical pairs use the same physical row sequences, retaining opaque reference positions and excluding invalid alignments; matching verse counts do not prove byte-identical extraction. Exact input SHA-256, registry SHA, version, per-corpus and contextual counts are in `alpha10-results.json`. The inputs and complete outputs are retained in a separate private benchmark checkpoint for reproducibility.
