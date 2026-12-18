# Chữ Nôm project roadmap

## Current priorities

1. Expand practical vocabulary coverage across multiple chapters and books; one fully rendered page is not sufficient. Alpha 8 addresses remaining Chapter 3 screenshot vocabulary, preserves earlier mappings, and expands contextual compound overrides and regression windows; retain the Alpha 6 space-width hyphen.
2. Collect representative passages and report coverage separately from transcription accuracy; continue device testing.
3. Establish a scholarly reference corpus and linguistic regression tests.
4. Resolve ambiguous readings using contextual compound rules and documented dictionary evidence; improve historical orthographic consistency. Track exact attestation separately from modern compositions and provisional automatic defaults; test short contextual windows, then compare against aligned Quốc Ngữ/Nôm passages.

## Possible future extension — traditional vertical reading mode

Status: proposed, deferred; not a commitment to implementation. Investigate an optional Smart Book reading mode inspired by historical Nôm editions such as Truyện Kiều. Characters should be upright and read top-to-bottom, with columns ordered right-to-left. Horizontal reading remains available and the default. Investigate vertical punctuation, mixed Latin/Nôm text, column wrapping and pagination, accessibility and navigation. Preserve the underlying Quốc Ngữ text and selection offsets, compound and discontinuous construction handling, learned-word highlighting, dictionary lookup, translation, pronunciation and export. Keep the interface and translation panels horizontal unless explicitly configured otherwise.

This is primarily a Smart Book renderer/LSPosed integration project, with font vertical metrics and OpenType vertical features assessed if needed. Do not start it until transcription accuracy and existing reading workflows are stable. Prototype with real historical reference material, then verify selection and rendering on device before considering adoption.

No font, module, or build changes are required to record this proposal.
