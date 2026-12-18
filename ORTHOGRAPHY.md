# Chữ Nôm Reading — orthographic policy v1.0

**Status:** adopted for Alpha 10 onward. Alpha 9's shipped font is the frozen baseline; adopting this policy does not retroactively change its glyphs. This is a project reading convention, not a claim that historical Chữ Nôm has one universally accepted spelling.

## Purpose

Render modern Quốc Ngữ as readable Hán-Nôm while preserving the original text, its Vietnamese meaning, and the reader's dictionary/selection functions. Use one stable preferred form **per lexical sense**, not one indiscriminate character per syllable. Historically attested alternate spellings remain valid, but preferred output is consistent. A historical edition is a reference for its own spelling, not a universal gold standard.

## Evidence hierarchy

1. **Primary scholarly reference:** Nguyễn Quang Hồng, *Tự điển Chữ Nôm dẫn giải* (2014), [digital edition, Vietnamese Nôm Preservation Foundation](https://nomfoundation.org/nom-tools/Tu-Dien-Chu-Nom-Dan_Giai?uiLang=vn). Consult the entry for the actual reading and meaning, including cited textual attestations. A primary entry reproduced on [Từ điển Hán Nôm](https://hvdic.thivien.net/) is acceptable when the entry explicitly identifies this dictionary. Record entry-level URL and the sense; a search hit or dictionary title alone is insufficient.
2. **Supporting scholarship:** Trần Văn Kiệm, *Giúp đọc Nôm và Hán-Việt*; Hồ Lê (ed.), *Bảng tra chữ Nôm*; the Institute of Hán-Nôm Studies and historical dictionaries (including Taberd). [VNPF collections](https://nomfoundation.org/nom-tools/Nom-Dictionary?uiLang=en) and Từ điển Hán Nôm provide access to these sources. For Sino-Vietnamese compounds also consult exact dictionary entries and their senses. Prefer direct attestation of the whole phrase over composing a modern expression.
3. **Primary texts:** aligned Quốc Ngữ/Nôm editions and manuscript or print facsimiles. Record the work, edition and locus. Agreement across independent sources is useful; multiple editions of Kiều are not independent linguistic samples. Preserve historical forms without treating all homographs as interchangeable.
4. **Candidate discovery only:** [Unihan](https://www.unicode.org/reports/tr38/) pronunciation field kVietnamese, Nôm Na Việt/Rime weights, character encodings and glyph availability. These identify possible representations but do not prove a reading's contextual meaning or preferred spelling.

A lower-tier source may justify a choice when higher-tier evidence is unavailable; label it accordingly. No source overrides contextual meaning, and absence from the consulted sources is not proof of invalidity.

## Selection rules

- For native Vietnamese use a Nôm character documented for the intended sense; for Sino-Vietnamese prefer the attested conventional spelling of the whole word.
- When the primary dictionary supports multiple forms equally, prefer a stable existing, well-attested form. For purely graphic Hán variants, favor the conventional traditional form documented for the Vietnamese reading. This is a tie-breaker, **not** a blanket traditional-Chinese conversion: some short forms are genuine historical Nôm.
- For differently constructed but equally valid Nôm spellings retain the established form unless a documented reason favors another. Do not select solely to maximize exact benchmark agreement or frequency.
- Where senses differ, use explicit phrase rules (longest matching phrase first); avoid assigning different meanings to the same spelling merely to increase coverage. Keep the existing fallback provisional or leave the syllable Latin where evidence is insufficient. Names and foreign strings require separate consideration.
- Modern compounds assembled from attested readings are provisional until an appropriate whole-word source or expert review confirms them. Never label them historical attestations.
- A change to a preferred form must cite source and sense, list accepted alternatives, and include a regression example. Record the existing form and migration rationale. Do not silently change existing dictionary/highlight behavior or the underlying Quốc Ngữ.

## Machine-readable policy

[benchmarks/orthography.json](benchmarks/orthography.json) is the v1.0 evidence register. It contains a deliberately small, reviewed seed set of sense-scoped equivalences and explicitly annotated contextual cases. It is not a comprehensive lexicon. Equivalence is **not transitive**, not inferred from pronunciation, not applied across different syllables, and is restricted by listed excluded contexts. The register requires source links, a sense, preferred form, and acceptance pairs. Where a reference spelling has other meanings for the same reading, exclude ambiguous contexts or defer the pair. Distinguish an orthographic preference from a linguistic judgment.

[benchmarks/evidence-inventory.json](benchmarks/evidence-inventory.json) is an inventory of every Alpha 9 curated default and compound. Each entry keeps its original evidence, if present, plus a review status and any applicable policy decision. A recorded historical or dictionary source indicates provenance, **not** new primary-source verification. Entries without individual evidence are legacy review items; auto-imported mappings remain provisional, even when Unihan lists a unique pronunciation.

## Accuracy reporting contract

Keep the original Alpha 8/9 exact reference and other-edition metrics unchanged for comparison. Add a mutually exclusive historical reference classification:

- exact reference match;
- documented equivalent for this reading and reference, with exclusions applied;
- other-edition match on the same aligned line and position, not independently verified as equivalent;
- rendered but unresolved disagreement;
- unconverted.

Opaque legacy code points are excluded from the scored denominator, as before. Report the exact + documented-variant score separately from the other-edition metric. An unreviewed disagreement is not a confirmed error. A figure including documented equivalents is still reference agreement, **not** semantic accuracy across modern or historical texts.

For reviewed contextual cases, independently label the shaped target as preferred, valid variant, confirmed wrong sense, explicitly unsupported/incorrect, unconverted, or unresolved. Only explicit annotations qualify a wrong-sense or incorrect result. Matching an exact reference can still be orthographically nonpreferred. Modern unannotated texts measure rendering coverage only. Report both counts and denominators; keep an independent holdout separate from development data.

## Reproducibility

Run policy checks from the repository root:

```sh
python -m unittest discover -s benchmarks -p 'test_orthography.py'
python benchmarks/orthography.py --curated reading-font/rules.json --inventory benchmarks/evidence-inventory.json --check
python benchmarks/audit_font.py --font /path/to/ChuNomReading-Regular.ttf --rules /path/to/generated/rules.json --input /path/to/extracted-corpora --output results.json
```

The audit loads the versioned register by default, records its SHA-256, preserves legacy metrics and shapes the explicit contextual cases. An alternate register can be supplied with `--orthography`; report its version and hash. Compare exact agreement across releases using identical corpus input hashes; compare variant-aware results only using the same policy registry hash.

Alpha 10 should first review conflicting legacy defaults and high-frequency homographs, apply evidence-backed preferred forms and contextual overrides, and run a genuinely held-out corpus. Do not declare a mismatch to be an error merely because the reference is different.

## Alpha 9 validation of policy v1.0

The existing Alpha 9 artifact was downloaded and its checksum verified. Actual HarfBuzz shaping of 15 selected target contexts produced 12 preferred forms and three documented variants (biết, này, interrogative sao). No target in this small selected test was classified wrong-sense, incorrect, unconverted or unresolved. All 12 policy unit tests and the constructed corpus smoke fixture passed. See [smoke-test results](benchmarks/orthography-v1-alpha9-smoke.json) and [fixture documentation](benchmarks/fixtures/README.md). The original seven large extracted corpora were not rerun here; their exact-reference results remain unchanged. No general variant-adjusted percentage is claimed. Next, reconstruct the benchmark inputs with SHA verification and evaluate the full corpus and independent holdout.

The primary dictionary also explicitly attests 𣋀 for interrogative use, not merely for stars. Thus a reference difference from 牢 is not on its own a wrong-sense error.
