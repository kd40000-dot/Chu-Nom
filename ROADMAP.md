# Chữ Nôm project roadmap

## Current priorities

**Orthographic policy v1.0 adopted:** [ORTHOGRAPHY.md](ORTHOGRAPHY.md) defines the primary dictionary, evidence hierarchy, preferred/alternate spelling rules, and variant-aware versus semantic scoring. The Alpha 9 font is frozen. Alpha 10 applies the first reviewed preferences and context-specific fixes and expands the explicit variant registry; legacy mappings still need ongoing source review. [Alpha 10 paired audit](benchmarks/alpha10-report.md) completed on 112,113 development occurrences and 2,672 holdout occurrences. Preserve these inputs for paired benchmarking; acquire a fresh independent holdout for future tuning. Next prioritize modern contextual accuracy and remaining legacy evidence review.

1. Expand practical vocabulary coverage across multiple chapters and books; one fully rendered page is not sufficient. Alpha 9 uses the Alpha 8 corpus benchmark to prioritize 95 unresolved syllables and 42 sense-specific compounds, preserves earlier curated mappings, and expands contextual regression windows; retain the Alpha 6 space-width hyphen.
2. Rerun the development corpus for every release, report coverage separately from reference agreement, and reserve an independent held-out corpus for the next evaluation; continue device testing.
3. Extend the aligned reference corpus beyond Truyện Kiều and Chinh phụ ngâm; add linguistic regression tests with independently reviewed sense-specific examples.
4. Resolve ambiguous readings using contextual compound rules and documented dictionary evidence; improve historical orthographic consistency. Track exact attestation separately from modern compositions and provisional automatic defaults; test short contextual windows, then compare against aligned Quốc Ngữ/Nôm passages.

## Possible future extension — traditional vertical reading mode

Status: proposed, deferred; not a commitment to implementation. Investigate an optional Smart Book reading mode inspired by historical Nôm editions such as Truyện Kiều. Characters should be upright and read top-to-bottom, with columns ordered right-to-left. Horizontal reading remains available and the default. Investigate vertical punctuation, mixed Latin/Nôm text, column wrapping and pagination, accessibility and navigation. Preserve the underlying Quốc Ngữ text and selection offsets, compound and discontinuous construction handling, learned-word highlighting, dictionary lookup, translation, pronunciation and export. Keep the interface and translation panels horizontal unless explicitly configured otherwise.

This is primarily a Smart Book renderer/LSPosed integration project, with font vertical metrics and OpenType vertical features assessed if needed. Do not start it until transcription accuracy and existing reading workflows are stable. Prototype with real historical reference material, then verify selection and rendering on device before considering adoption.

No font, module, or build changes are required to record this proposal.
