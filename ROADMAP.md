# Chữ Nôm project roadmap

## Current priorities

1. Device validation of Alpha 5 reading font.
2. Establish a scholarly reference corpus and regression tests for transcription accuracy.
3. Resolve ambiguous readings using contextual compound rules and documented dictionary evidence.
4. Improve vocabulary coverage and historical orthographic consistency.

## Possible future extension — traditional vertical reading mode

Status: proposed, deferred; not a commitment to implementation. Investigate an optional Smart Book reading mode inspired by historical Nôm editions such as Truyện Kiều. Characters should be upright and read top-to-bottom, with columns ordered right-to-left. Horizontal reading remains available and the default. Investigate vertical punctuation, mixed Latin/Nôm text, column wrapping and pagination, accessibility and navigation. Preserve the underlying Quốc Ngữ text and selection offsets, compound and discontinuous construction handling, learned-word highlighting, dictionary lookup, translation, pronunciation and export. Keep the interface and translation panels horizontal unless explicitly configured otherwise.

This is primarily a Smart Book renderer/LSPosed integration project, with font vertical metrics and OpenType vertical features assessed if needed. Do not start it until transcription accuracy and existing reading workflows are stable. Prototype with real historical reference material, then verify selection and rendering on device before considering adoption.

No font, module, or build changes are required to record this proposal.
